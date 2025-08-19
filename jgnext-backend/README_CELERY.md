# JGNEXT Celery Async Workers & Scheduled Tasks

## Running Celery on Windows

> **Note:** Celery Beat (`-B`) does not work on Windows. Run worker and beat in separate terminals.

### 1. Start Redis
```
redis-server
```

### 2. Start Celery Worker
```
celery -A src.worker.celery_app worker --loglevel=info -Q reports
```

### 3. Start Celery Beat (scheduler)
```
celery -A src.worker.celery_app beat --loglevel=info
```

## Available Periodic Tasks
- **Weekly report for all users**: Runs every Monday at midnight
- **Cleanup old reports**: Runs daily
- **Aggregate daily metrics**: Runs daily at 01:00
- **Cache warming**: Runs daily at 06:00
- **Cleanup old task results**: Runs daily (configurable)

## Monitoring & Dashboard
- **Metrics**: Prometheus metrics available at `/metrics` endpoint
- **Dashboard**: View recent scheduled task status at `/tasks/dashboard`

## Task Result Storage
- Results are stored in `task_results.db` (SQLite)
- Old results are cleaned up automatically

## Testing
Run all Celery-related tests:
```
pytest -v tests/test_tasks/
```

## Troubleshooting
- If you see `DeprecationWarning` for SQLAlchemy or FastAPI events, code is now refactored for compatibility.
- For any issues with task status in tests, ensure `celery.result.AsyncResult` is patched, not `celery_app.AsyncResult`.

## Extending
- Add new tasks in `src/worker/tasks.py` or `src/worker/tasks_extra.py`
- Add new schedules in `src/worker/schedule.py`
- Extend dashboard in `src/api/routes/tasks_dashboard.py`
