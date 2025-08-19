import os
import asyncio
import time
import json
import logging
from logging import StreamHandler
from typing import Optional

from fastapi import FastAPI, Request, Response

# Import the metrics module we created. Try multiple fallbacks for different package roots.
try:
    from src.core import metrics
except Exception:
    try:
        # If running as package-rooted differently
        from core import metrics
    except Exception:
        # Last resort: import by path via importlib
        import importlib
        try:
            metrics = importlib.import_module("src.core.metrics")
        except Exception:
            metrics = importlib.import_module("core.metrics")

# SQLAlchemy imports (works with SQLAlchemy 1.4+)
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

# Support for async/sync engines
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./jgnext.db")
METRICS_UPDATE_INTERVAL_SECONDS = int(os.getenv("METRICS_UPDATE_INTERVAL_SECONDS", "30"))

app = FastAPI(title="JGNEXT API (instrumented)")

# ---------------------------
# Logging: JSON structured to stdout (Loki friendly)
# ---------------------------

class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data = {
            "ts": int(record.created * 1000),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        # Include extra fields if present (use logger.* with extra={"user":..})
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            data.update(record.extra)
        # Add exception info if present
        if record.exc_info:
            data["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(data, ensure_ascii=False)


def setup_logging():
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    handler = StreamHandler()
    handler.setFormatter(JSONFormatter())
    # remove other handlers to avoid duplicate logs in some runtimes
    if root.handlers:
        root.handlers = []
    root.addHandler(handler)

    # Make sure uvicorn loggers propagate to root
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logging.getLogger(name).handlers = []
        logging.getLogger(name).propagate = True


setup_logging()
logger = logging.getLogger("jgnext.instrumentation")

# ---------------------------
# Database: detect async vs sync and build sessions
# ---------------------------

is_async = DATABASE_URL.startswith("sqlite+aiosqlite") or "+async" in DATABASE_URL or DATABASE_URL.find("+async") != -1

async_engine: Optional[object] = None
async_session: Optional[async_sessionmaker] = None
sync_engine = None
sync_session_factory = None

if is_async:
    # create async engine
    async_engine = create_async_engine(DATABASE_URL, future=True, echo=False)
    async_session = async_sessionmaker(async_engine, expire_on_commit=False)
    logger.info(f"Using async SQLAlchemy engine for DATABASE_URL={DATABASE_URL}")
else:
    sync_engine = create_engine(DATABASE_URL, future=True)
    sync_session_factory = sessionmaker(bind=sync_engine)
    logger.info(f"Using sync SQLAlchemy engine for DATABASE_URL={DATABASE_URL}")

# ---------------------------
# DB helpers to count users
# ---------------------------

async def count_users_async(session: AsyncSession) -> int:
    # try common table names
    for t in ("users", "user", "Users", "User"):
        try:
            res = await session.execute(text(f"SELECT COUNT(*) AS c FROM {t}"))
            scalar = res.scalar_one_or_none()
            if scalar is None:
                return 0
            return int(scalar)
        except Exception:
            # ignore and try next
            continue
    return 0


def count_users_sync(session) -> int:
    for t in ("users", "user", "Users", "User"):
        try:
            res = session.execute(text(f"SELECT COUNT(*) AS c FROM {t}"))
            row = res.fetchone()
            if row is None:
                return 0
            # SQLAlchemy Row allows indexing by 0 or column name
            val = row[0] if len(row) > 0 else row["c"]
            return int(val or 0)
        except Exception:
            continue
    return 0

# ---------------------------
# Background updater for Gauge
# ---------------------------

async def periodic_total_usuarios_updater():
    logger.info("Starting periodic total_usuarios updater")
    try:
        while True:
            try:
                if is_async and async_session is not None:
                    async with async_session() as s:
                        n = await count_users_async(s)
                else:
                    # sync path run in threadpool to avoid blocking loop
                    loop = asyncio.get_running_loop()
                    n = await loop.run_in_executor(None, _count_users_sync_blocking)
                metrics.set_total_usuarios(n)
                logger.info("Updated total_usuarios", extra={"extra": {"total_usuarios": n}})
            except Exception as e:
                logger.exception("Failed to update total_usuarios")
            await asyncio.sleep(METRICS_UPDATE_INTERVAL_SECONDS)
    except asyncio.CancelledError:
        logger.info("periodic_total_usuarios_updater cancelled")
        raise

def _count_users_sync_blocking() -> int:
    if sync_session_factory is None:
        return 0
    with sync_session_factory() as s:
        return count_users_sync(s)

# ---------------------------
# Middleware: measure requests, latency, errors
# ---------------------------

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = metrics.perf_time()
    path = request.url.path
    method = request.method
    try:
        response = await call_next(request)
        status = response.status_code
    except Exception as exc:
        # increment exception metric and re-raise after recording
        metrics.http_exceptions_total.inc()
        # record metrics for error path
        elapsed = metrics.perf_time() - start
        metrics.http_request_duration_seconds.labels(method=method, path=path).observe(elapsed)
        metrics.http_requests_total.labels(method=method, path=path, status=str(500)).inc()
        logger.exception("Unhandled exception during request", extra={"extra": {"path": path, "method": method}})
        raise
    else:
        elapsed = metrics.perf_time() - start
        # use path and method labels (keep path raw; if you want to reduce cardinality, normalize path here)
        metrics.http_request_duration_seconds.labels(method=method, path=path).observe(elapsed)
        metrics.http_requests_total.labels(method=method, path=path, status=str(status)).inc()
        return response

# ---------------------------
# /metrics endpoint
# ---------------------------

@app.get("/metrics")
async def metrics_endpoint():
    """
    Prometheus scrape endpoint. Updates total_usuarios before returning.
    """
    # refresh total_usuarios on scrape for immediate accuracy
    try:
        if is_async and async_session is not None:
            async with async_session() as s:
                n = await count_users_async(s)
        else:
            loop = asyncio.get_running_loop()
            n = await loop.run_in_executor(None, _count_users_sync_blocking)
        metrics.set_total_usuarios(n)
    except Exception:
        logger.exception("Error updating total_usuarios on scrape; returning last known value")

    payload, content_type = metrics.metrics_payload()
    return Response(content=payload, media_type=content_type)

# ---------------------------
# App lifecycle: start/stop background worker
# ---------------------------


from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    # Startup
    loop = asyncio.get_running_loop()
    app.state._metrics_updater_task = loop.create_task(periodic_total_usuarios_updater())
    logger.info("App startup complete; metrics updater started")
    yield
    # Shutdown
    task = getattr(app.state, "_metrics_updater_task", None)
    if task:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    try:
        if async_engine is not None:
            await async_engine.dispose()
        if sync_engine is not None:
            sync_engine.dispose()
    except Exception:
        logger.exception("Error during engine dispose")
    logger.info("App shutdown complete")

app = FastAPI(title="JGNEXT API (instrumented)", lifespan=lifespan)
