import os
import time
import asyncio
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST

# multiprocess support
MULTIPROC_DIR = os.environ.get("PROMETHEUS_MULTIPROC_DIR")
try:
    from prometheus_client import multiprocess
except Exception:
    multiprocess = None

# registry
registry = CollectorRegistry()
if MULTIPROC_DIR and multiprocess is not None:
    multiprocess.MultiProcessCollector(registry)

# metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
    registry=registry,
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration seconds",
    ["method", "path"],
    registry=registry,
)

http_exceptions_total = Counter(
    "http_exceptions_total",
    "Total unhandled exceptions",
    registry=registry,
)

# custom gauge
jgnext_total_usuarios = Gauge("jgnext_total_usuarios", "Total number of users in the User table", registry=registry)

# internal state for optional async counting
_async_session_maker = None
_refresh_interval = 30
_updater_task_name = "_metrics_total_usuarios_updater"


def _set_async_session_maker(maker, refresh_interval: int = 30):
    global _async_session_maker, _refresh_interval
    _async_session_maker = maker
    _refresh_interval = int(refresh_interval or 30)


async def _count_users_async(session):
    from sqlalchemy import text

    for t in ("users", "user", "Users", "User"):
        try:
            res = await session.execute(text(f"SELECT COUNT(*) AS c FROM {t}"))
            scalar = res.scalar_one_or_none()
            if scalar is None:
                return 0
            return int(scalar)
        except Exception:
            continue
    return 0


async def _periodic_updater(app):
    import logging

    logger = logging.getLogger("jgnext.metrics")
    try:
        while True:
            try:
                if _async_session_maker is not None:
                    async with _async_session_maker() as s:
                        n = await _count_users_async(s)
                    set_total_usuarios(n)
                    logger.info("metrics.updated_total_usuarios", extra={"total_usuarios": n})
            except Exception:
                logger.exception("Failed to update total_usuarios")
            await asyncio.sleep(_refresh_interval)
    except asyncio.CancelledError:
        logger.info("metrics.updater_cancelled")
        raise


def setup_metrics(app, async_session_maker=None, refresh_interval: int = 30, normalize_path_fn=None):
    if async_session_maker is not None:
        _set_async_session_maker(async_session_maker, refresh_interval)

    def _make_middleware(normalize_fn):
        async def _metrics_middleware(request, call_next):
            start = time.time()
            path = request.url.path
            if normalize_fn:
                try:
                    path = normalize_fn(path)
                except Exception:
                    pass
            method = request.method
            status = None
            try:
                response = await call_next(request)
                status = response.status_code
            except Exception:
                http_exceptions_total.inc()
                elapsed = time.time() - start
                status = 500  # Ensure status is set before using
                http_request_duration_seconds.labels(method=method, path=path).observe(elapsed)
                http_requests_total.labels(method=method, path=path, status=str(status)).inc()
                raise
            else:
                elapsed = time.time() - start
                http_request_duration_seconds.labels(method=method, path=path).observe(elapsed)
                http_requests_total.labels(method=method, path=path, status=str(status)).inc()
                return response

        return _metrics_middleware

    try:
        existing = getattr(app.state, "_metrics_middleware_installed", False)
    except Exception:
        existing = False
    if not existing:
        app.middleware("http")(_make_middleware(normalize_path_fn))
        app.state._metrics_middleware_installed = True


    from contextlib import asynccontextmanager
    @asynccontextmanager
    async def metrics_lifespan(app):
        # Startup
        if _async_session_maker is not None:
            loop = asyncio.get_running_loop()
            task = loop.create_task(_periodic_updater(app))
            setattr(app.state, _updater_task_name, task)
        yield
        # Shutdown
        task = getattr(app.state, _updater_task_name, None)
        if task:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass


async def metrics_endpoint():
    try:
        if _async_session_maker is not None:
            async with _async_session_maker() as s:
                n = await _count_users_async(s)
            set_total_usuarios(n)
    except Exception:
        import logging

        logging.getLogger("jgnext.metrics").exception("Error updating total_usuarios on scrape")

    payload = generate_latest(registry)
    from starlette.responses import Response

    return Response(content=payload, media_type=CONTENT_TYPE_LATEST)


def metrics_payload():
    payload = generate_latest(registry)
    return payload, CONTENT_TYPE_LATEST


def set_total_usuarios(value: int):
    jgnext_total_usuarios.set(int(value))


def perf_time():
    return time.time()
