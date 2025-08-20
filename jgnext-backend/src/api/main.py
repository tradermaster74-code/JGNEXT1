"""
API-focused FastAPI application entrypoint.

Features:
- FastAPI initialization
- CORS allowing only a single configured origin (env var)
- Modular route inclusion from src.api (v1 routers)
- Root health check at "/" returning {"status": "API Online"}
"""

import os
import logging
import sys
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Import the modular API router (which includes versioned routers)
from .routes import tasks, tasks_dashboard
from . import router as api_router
from src.api.v1 import users as users_v1, activities as activities_v1, insights as insights_v1
# Legacy/older app routers (some routes live under the `app` package). Import agent router
# so tests that expect /api/agents/ work against this FastAPI instance.
try:
    from app.routers.agent import router as agents_router
except Exception:
    agents_router = None

# Prometheus metrics utilities
from src.core import metrics

# JSON structured logging
try:
    from pythonjsonlogger import jsonlogger
    JSONLOGGER_AVAILABLE = True
except Exception:
    JSONLOGGER_AVAILABLE = False


def configure_logging(level: str = "INFO"):
    root = logging.getLogger()
    root.setLevel(level)
    # remove default handlers to avoid duplicate logs
    for h in list(root.handlers):
        root.removeHandler(h)
    handler = logging.StreamHandler(stream=sys.stdout)
    if JSONLOGGER_AVAILABLE:
        fmt = jsonlogger.JsonFormatter('%(asctime)s %(levelname)s %(name)s %(message)s')
        handler.setFormatter(fmt)
    else:
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(name)s - %(message)s')
        handler.setFormatter(formatter)
    root.addHandler(handler)


# Resolve allowed origin from environment (fallback to localhost)
# You can set one of these env vars: API_ALLOWED_ORIGIN, ALLOWED_ORIGIN, FRONTEND_ORIGIN
ALLOWED_ORIGIN = (
    os.getenv("API_ALLOWED_ORIGIN")
    or os.getenv("ALLOWED_ORIGIN")
    or os.getenv("FRONTEND_ORIGIN")
    or "http://localhost:3000"
)


LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
configure_logging(LOG_LEVEL)
logger = logging.getLogger("jgnext.api")


app = FastAPI(
    title="JGNEXT API",
    version="0.1.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ALLOWED_ORIGINS", ALLOWED_ORIGIN).split(',')],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include task routes

app.include_router(tasks.router)
app.include_router(tasks_dashboard.router)

# Register v1 routers explicitly at two places: root (e.g. /users) and under /api/v1
# This ensures both /users and /api/v1/users behave identically and avoids the
# relative-import package routing ambiguity that was causing 405/404 differences in tests.
app.include_router(users_v1.router)
app.include_router(activities_v1.router)
app.include_router(insights_v1.router)

# Mount versioned API under /api/v1 via packaged router (keeps grouping consistent)
app.include_router(api_router)

# Include legacy agents router when available so /api/agents/ is exposed
if agents_router is not None:
    app.include_router(agents_router)


# Optional: import an async SQLAlchemy sessionmaker from your project to enable total_usuarios gauge
# Set environment variable ASYNC_SESSION_MAKER to e.g. "src.db:async_session_maker"
async_session_maker = None
async_session_maker_path = os.getenv("ASYNC_SESSION_MAKER")
if async_session_maker_path:
    try:
        module_path, attr = async_session_maker_path.split(":", 1)
        import importlib
        mod = importlib.import_module(module_path)
        async_session_maker = getattr(mod, attr)
        logger.info("Loaded async_session_maker from %s", async_session_maker_path)
    except Exception:
        logger.exception("Failed to import async_session_maker from %s", async_session_maker_path)

# If ASYNC_SESSION_MAKER wasn't provided, try to auto-detect a common AsyncSessionLocal
if async_session_maker is None:
    try:
        # common location in this repo
        from src.core.database import AsyncSessionLocal

        async_session_maker = AsyncSessionLocal
        logger.info("Auto-detected AsyncSessionLocal from src.core.database")
    except Exception:
        # last attempt: try app.database.session (older layouts)
        try:
            from app.database.session import AsyncSessionLocal as AsyncSessionLocal2

            async_session_maker = AsyncSessionLocal2
            logger.info("Auto-detected AsyncSessionLocal from app.database.session")
        except Exception:
            # give up quietly; metrics will run without DB-backed total_usuarios
            logger.info("No AsyncSessionLocal auto-detected; total_usuarios gauge will be disabled unless ASYNC_SESSION_MAKER is set")


# Setup metrics (middleware + optional background refresh)
metrics.setup_metrics(app, async_session_maker=async_session_maker, refresh_interval=int(os.getenv("METRICS_REFRESH_INTERVAL", "30")))


# Root route for basic health/status check
@app.get("/")
async def root():
    return {"status": "API Online"}


# Note: we do not use the packaged api_router to avoid duplicate/ambiguous route
# registrations that can arise from nested include_router calls.


# Expose /metrics explicitly (if you prefer to control path)
@app.get('/metrics')
async def metrics_route():
    return metrics.metrics_endpoint()


# Global exception handler to log errors structured
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception processing request %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

# Use FastAPI lifespan context for startup logging
from contextlib import asynccontextmanager
@asynccontextmanager
async def lifespan(app):
    logger.info('Application startup complete', extra={"service": "jgnext"})
    # Ensure DB schema exists when appropriate (tests or explicit env var)
    try:
        auto_init = False
        # Respect explicit environment flag
        if os.getenv('FORCE_INIT_DB', '').lower() in ('1', 'true', 'yes'):
            auto_init = True
        # Detect pytest environment by presence of PYTEST_* env vars
        elif any(k.startswith('PYTEST') for k in os.environ.keys()):
            auto_init = True
        # Allow test env marker
        elif os.getenv('JGNEXT_ENV', '').lower() == 'test':
            auto_init = True

        if auto_init:
            from src.models.db import init_db
            init_db()
            logger.info('Database init_db executed')
        else:
            logger.info('Skipping DB init on startup (FORCE_INIT_DB not set and not running tests)')
    except Exception:
        logger.exception('Failed to initialize DB schema')
    try:
        routes = len(app.routes)
        logger.info('Registered routes', extra={"routes": routes})
    except Exception:
        logger.exception('Failed to count routes on startup')
    yield
    # No shutdown logic needed here
app.router.lifespan_context = lifespan

