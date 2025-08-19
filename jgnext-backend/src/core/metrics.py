import time
import asyncio
import logging
from typing import Optional

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client.exposition import choose_encoder
from starlette.responses import Response

# Metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'http_status']
)

http_request_latency = Histogram(
    'http_request_latency_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint']
)

http_exceptions_total = Counter(
    'http_exceptions_total',
    'Count of unhandled exceptions'
)

# Custom gauge for total users (dynamic)
total_usuarios = Gauge(
    'total_usuarios',
    'Total number of users in the users table'
)

# Task metrics
task_started_counter = Counter(
    'jgnext_task_started_total',
    'Number of tasks started',
    ['task_type']
)

task_completed_counter = Counter(
    'jgnext_task_completed_total',
    'Number of tasks completed',
    ['task_type', 'status']
)

task_duration_histogram = Histogram(
    'jgnext_task_duration_seconds',
    'Task execution duration in seconds',
    ['task_type'],
    buckets=(1, 5, 10, 30, 60, 120, 300, 600, 1800, 3600)
)

logger = logging.getLogger("jgnext.metrics")


async def refresh_total_users(async_session_maker) -> None:
    """Refresh the `total_usuarios` gauge using an async SQLAlchemy sessionmaker.

    async_session_maker: callable that returns an async session, e.g. sessionmaker(..., class_=AsyncSession)
    """
    try:
        import sqlalchemy as sa
        async with async_session_maker() as session:
            # Run simple scalar query
            result = await session.execute(sa.text("SELECT COUNT(*) FROM users"))
            count = result.scalar_one()
            total_usuarios.set(count)
            logger.debug("total_usuarios updated", extra={"count": count})
    except Exception as e:
        logger.exception("Failed to refresh total_usuarios: %s", e)


async def _background_refresh_loop(async_session_maker, interval_seconds: int):
    while True:
        await refresh_total_users(async_session_maker)
        await asyncio.sleep(interval_seconds)


def metrics_endpoint():
    """Starlette/FastAPI compatible endpoint callable returning Prometheus metrics."""
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


def setup_metrics(app, async_session_maker: Optional[object] = None, refresh_interval: int = 30):
    """
    Attach metrics middleware and (optionally) start a background task to refresh dynamic metrics.

    - app: FastAPI instance
    - async_session_maker: optional async sessionmaker to query users count
    - refresh_interval: seconds between dynamic gauge refreshes
    """

    # Register /metrics route if not present
    if not any(route.path == "/metrics" for route in app.routes):
        app.add_api_route("/metrics", lambda: metrics_endpoint(), methods=["GET"])  # simple wrapper

    @app.middleware("http")
    async def _metrics_middleware(request, call_next):
        start = time.time()
        method = request.method
        path = request.url.path
        status = None
        try:
            response = await call_next(request)
            status = getattr(response, "status_code", 200)
        except Exception as exc:
            # Record exception and re-raise
            http_exceptions_total.inc()
            http_requests_total.labels(method, path, "500").inc()
            http_request_latency.labels(method, path).observe(time.time() - start)
            raise
        finally:
            elapsed = time.time() - start
            try:
                http_request_latency.labels(method, path).observe(elapsed)
                # ensure status is a string code
                code = str(status) if status is not None else "-"
                http_requests_total.labels(method, path, code).inc()
            except Exception:
                # Metrics should not break the app
                logger.exception("Failed to record metrics for %s %s", method, path)
        return response

    # Use FastAPI lifespan context for background task management
    if async_session_maker is not None:
        from contextlib import asynccontextmanager
        @asynccontextmanager
        async def lifespan(app):
            # Startup: spawn background task
            task = asyncio.create_task(_background_refresh_loop(async_session_maker, refresh_interval))
            app.state._metrics_refresh_task = task
            yield
            # Shutdown: cancel background task
            task = getattr(app.state, "_metrics_refresh_task", None)
            if task:
                task.cancel()
        app.router.lifespan_context = lifespan


# For backwards compatibility and testing: helper to update gauge synchronously using a sync engine
def refresh_total_users_sync(sync_engine) -> None:
    try:
        import sqlalchemy as sa
        with sync_engine.connect() as conn:
            result = conn.execute(sa.text("SELECT COUNT(*) FROM users"))
            count = result.scalar_one()
            total_usuarios.set(count)
            logger.debug("total_usuarios updated (sync)", extra={"count": count})
    except Exception as e:
        logger.exception("Failed to refresh total_usuarios (sync): %s", e)
