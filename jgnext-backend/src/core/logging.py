"""Structured logging utilities.

Features:
- JSON-formatted logs (stdout)
- Log level control via env LOG_LEVEL (default INFO)
- Helpers to integrate with Uvicorn loggers
- Optional future integration hooks for Loki and Prometheus
"""
from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional


DEFAULT_LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


class JSONFormatter(logging.Formatter):
    """Minimal JSON formatter for logging records."""

    def format(self, record: logging.LogRecord) -> str:
        base: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "func": record.funcName,
            "line": record.lineno,
        }

        # Include exception info if present
        if record.exc_info:
            base["exc_info"] = self.formatException(record.exc_info)

        # Attach extra fields not part of standard LogRecord attributes
        standard_attrs = set(vars(logging.LogRecord("x", 0, "x", 0, "x", (), None)).keys())
        for key, value in record.__dict__.items():
            if key not in standard_attrs and key not in base:
                try:
                    json.dumps(value)  # ensure serializable
                    base[key] = value
                except Exception:
                    base[key] = str(value)

        return json.dumps(base, ensure_ascii=False)


def _parse_level(level_str: Optional[str]) -> int:
    if not level_str:
        level_str = DEFAULT_LOG_LEVEL
    return getattr(logging, level_str.upper(), logging.INFO)


def setup_logging(level: Optional[str] = None) -> None:
    """Configure root and uvicorn loggers with JSON output."""
    log_level = _parse_level(level)

    root = logging.getLogger()
    root.setLevel(log_level)

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(JSONFormatter())

    # Clear existing handlers to avoid duplicate logs in reload
    root.handlers = [handler]

    # Align common loggers
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "fastapi"):
        lg = logging.getLogger(name)
        lg.setLevel(log_level)
        lg.handlers = [handler]
        lg.propagate = False


def add_loki_handler(url: Optional[str] = None, labels: Optional[Dict[str, str]] = None) -> bool:
    """Optionally attach a Loki handler if logging_loki is installed.

    Returns True if attached; False otherwise.
    """
    url = url or os.getenv("LOKI_ENDPOINT")
    if not url:
        return False
    try:
        import logging_loki  # type: ignore

        loki_handler = logging_loki.LokiHandler(
            url=url,
            tags=labels or {"app": "jgnext-backend"},
            version="1",
        )
        loki_handler.setFormatter(JSONFormatter())
        logging.getLogger().addHandler(loki_handler)
        return True
    except Exception:
        return False


def enable_prometheus_metrics() -> bool:
    """Optionally increment counters per log level if prometheus_client is available.

    Exposes counters: jgnext_log_total{level="info|warning|error|..."}
    Returns True if enabled; False otherwise.
    """
    try:
        from prometheus_client import Counter  # type: ignore

        counter = Counter(
            "jgnext_log_total", "Total de logs emitidos", labelnames=("level",)
        )

        class MetricsFilter(logging.Filter):
            def filter(self, record: logging.LogRecord) -> bool:  # noqa: D401
                counter.labels(level=record.levelname.lower()).inc()
                return True

        logging.getLogger().addFilter(MetricsFilter())
        return True
    except Exception:
        return False


def get_logger(name: Optional[str] = None) -> logging.Logger:
    return logging.getLogger(name)
