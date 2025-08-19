JGNEXT - Metrics & Logging

This document explains how to enable Prometheus metrics (including multiprocess support), JSON logging for Loki, and how to run the FastAPI app.

Dependencies
- prometheus-client
- sqlalchemy>=1.4
- aiosqlite (for sqlite async) or asyncpg (for postgres async)

Install example:

```powershell
pip install prometheus-client sqlalchemy aiosqlite
```

Prometheus multiprocess mode (Gunicorn/uvicorn workers)
1. Create a directory for multiprocess metric files: e.g. `/tmp/jgnext-prom-mp`
2. Export `PROMETHEUS_MULTIPROC_DIR` to that path in your systemd/service/gunicorn env.
3. Ensure the directory is writable by worker processes and cleaned on restart.

Example systemd snippet (environment):

```
Environment=PROMETHEUS_MULTIPROC_DIR=/tmp/jgnext-prom-mp
``` 

Gunicorn example (use uvicorn workers):

```bash
mkdir -p /tmp/jgnext-prom-mp
export PROMETHEUS_MULTIPROC_DIR=/tmp/jgnext-prom-mp
# run 4 workers
gunicorn -k uvicorn.workers.UvicornWorker src.api.main:app -w 4
```

When `PROMETHEUS_MULTIPROC_DIR` is set the metrics module will use MultiProcessCollector and prometheus_client will aggregate metrics across worker processes.

Notes about logging (Loki)
- The app logs JSON to stdout. Configure your logging agent (promtail) to scrape container stdout or systemd journal and send to Loki.
- Fields included: `ts` (ms), `level`, `logger`, `msg`, optional `extra`, `exc_info`.

Prometheus scraping
- Add a scrape job for your service target: `/metrics` endpoint.
- For single-process deployment: scrape the app instance.
- For multiprocess (gunicorn): scrape the worker aggregator (same endpoint) but ensure the `PROMETHEUS_MULTIPROC_DIR` is set and used by the process that handles metrics (the collector is attached on import).

Database
- Set `DATABASE_URL` environment variable to the correct connection string, e.g.:
  - sqlite async: `sqlite+aiosqlite:///./jgnext.db`
  - postgres async: `postgresql+asyncpg://user:pass@host/db`

Configuration env variables
- `DATABASE_URL` - DB connection (default: `sqlite+aiosqlite:///./jgnext.db`)
- `METRICS_UPDATE_INTERVAL_SECONDS` - background updater interval (default: 30)
- `PROMETHEUS_MULTIPROC_DIR` - enable prometheus multiprocess mode when set

Cardinality and path labels
- The middleware labels metrics with raw `path`. Consider normalizing paths (replacing ids) to reduce label cardinality in production.

Troubleshooting
- If metrics are missing under gunicorn, verify `PROMETHEUS_MULTIPROC_DIR` is set and writable.
- If user count is always 0, confirm the `User` table name (users/user) or adjust SQL in `src/api/main.py`.
