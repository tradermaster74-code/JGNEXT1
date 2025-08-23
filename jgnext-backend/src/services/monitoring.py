"""
Proactive monitoring and auto-healing service for JGNEXT.

Monitors:
- Client balances (ai_credits.db)
- API errors (via audit logs)
- Celery worker health/failures

Behaviors:
- If balance < 20% (or below absolute minimum), send alert to client + admin
- If worker fails, attempt auto-healing using env command and alert
- Register alerts in the agents streaming bus (via audit event queue) with emojis

Celery Integration:
- Periodic task monitor_health (schedule via Celery Beat)
- Signal handlers for task_failure and worker lifecycle
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import aiosqlite
from celery.signals import task_failure, worker_ready, worker_shutdown

from src.worker.celery_app import celery_app, logger as celery_logger
from src.services.audit import emit_audit_event
from src.models.db import SessionLocal
from src.models.audit import AuditLog

logger = logging.getLogger("jgnext.monitoring")


# Emojis for alert kinds
EMOJI = {
    "low_balance": "⚠️",
    "api_errors": "🚨",
    "worker_down": "🛠️",
    "worker_up": "✅",
    "autoheal": "🔄",
}


def _is_memory_broker() -> bool:
    try:
        url = getattr(celery_app.conf, "broker_url", "")
        return isinstance(url, str) and url.startswith("memory://")
    except Exception:
        return False


def _fire_and_forget(coro):
    def _run():
        try:
            asyncio.run(coro)
        except Exception:  # pragma: no cover - background guard
            logger.exception("monitoring background task failed")
    t = threading.Thread(target=_run, daemon=True)
    t.start()


async def publish_agent_alert(kind: str, message: str, meta: Optional[Dict[str, Any]] = None, *, agent_id: str = "monitoring-bot", severity: str = "info") -> None:
    """Publish an alert event into the agents streaming bus (via audit queue)."""
    ev = {
        "event": "agent_alert",
        "agentId": agent_id,
        "skill": "monitoring",
        "kind": kind,
        "emoji": EMOJI.get(kind, "ℹ️"),
        "severity": severity,
        "message": message,
        "meta": meta or {},
        "ts": time.time(),
    }
    try:
        await emit_audit_event(ev)
    except Exception:
        logger.exception("failed to emit audit event for alert")
    # Also notify admin channels (best-effort). By default await to ensure delivery in tests
    # and synchronous contexts; set MONITOR_ASYNC_NOTIFY=1 to use fire-and-forget background.
    try:
        async_notify = os.getenv("MONITOR_ASYNC_NOTIFY", "").lower() in ("1", "true", "yes")
        if async_notify:
            _fire_and_forget(notify_admin_channels(kind, message, meta or {}, severity=severity))
        else:
            await notify_admin_channels(kind, message, meta or {}, severity=severity)
    except Exception:
        pass


async def notify_admin_channels(kind: str, message: str, meta: Dict[str, Any], *, severity: str = "info") -> None:
    """Notify admin via Slack webhook and/or Email (best-effort, env-configured)."""
    tasks = []
    if os.getenv("SLACK_WEBHOOK_URL"):
        tasks.append(asyncio.to_thread(_post_slack_webhook, message, meta, severity))
    if os.getenv("EMAIL_TO") and os.getenv("EMAIL_SMTP_HOST"):
        subj = f"[JGNEXT] {severity.upper()} {kind}"
        body = f"{message}\n\n{json.dumps(meta, ensure_ascii=False, indent=2)}"
        tasks.append(asyncio.to_thread(_send_email, subj, body))
    if tasks:
        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        except Exception:
            logger.exception("notify_admin_channels failed")


def _post_slack_webhook(message: str, meta: Dict[str, Any], severity: str) -> None:
    import urllib.request
    import urllib.error
    url = os.getenv("SLACK_WEBHOOK_URL")
    if not url:
        return
    payload = {
        "text": f"{message}",
        "attachments": [
            {"color": "danger" if severity == "critical" else ("warning" if severity == "warning" else "#36a64f"),
             "fields": [
                 {"title": "Severity", "value": severity, "short": True},
                 {"title": "Meta", "value": "```" + json.dumps(meta, ensure_ascii=False, indent=2) + "```", "short": False},
             ]}
        ]
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as _resp:
            _ = _resp.read()
    except Exception:
        logger.exception("failed to post slack webhook")


def _send_email(subject: str, body: str) -> None:
    import smtplib
    from email.message import EmailMessage
    host = os.getenv("EMAIL_SMTP_HOST")
    if not host:
        return
    port = int(os.getenv("EMAIL_SMTP_PORT", "587"))
    user = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")
    email_from = os.getenv("EMAIL_FROM", user or "noreply@jgnext")
    email_to = os.getenv("EMAIL_TO")
    if not email_to:
        return
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = email_from
    msg["To"] = email_to
    msg.set_content(body)
    try:
        with smtplib.SMTP(host, port, timeout=10) as s:
            s.starttls()
            if user and password:
                s.login(user, password)
            s.send_message(msg)
    except Exception:
        logger.exception("failed to send email notification")


# ---------------- Client balances monitoring -----------------

async def _detect_balance_schema(db: aiosqlite.Connection) -> Optional[Tuple[str, str, Optional[str], Optional[str]]]:
    """Try to detect a table with balance and optional limit columns.

    Returns a tuple: (table, id_col, name_col, balance_col, limit_col?)
    """
    candidates_balance = {"balance", "credits", "credito", "saldo"}
    candidates_limit = {"credit_limit", "limit", "max_credits", "initial_balance", "saldo_inicial"}
    candidates_name = {"name", "username", "company", "user_name", "client_name"}
    candidates_id = {"id", "user_id", "client_id", "customer_id"}

    async with db.execute("SELECT name FROM sqlite_master WHERE type='table'") as c:
        tables = [r[0] for r in await c.fetchall()]

    for table in tables:
        async with db.execute(f"PRAGMA table_info({table})") as c:
            cols = [row[1] for row in await c.fetchall()]  # name is at index 1
        colset = set(col.lower() for col in cols)
        bal = next((x for x in candidates_balance if x in colset), None)
        if not bal:
            continue
        lim = next((x for x in candidates_limit if x in colset), None)
        name = next((x for x in candidates_name if x in colset), None)
        idc = next((x for x in candidates_id if x in colset), None)
        # Require id and balance at minimum
        if idc and bal:
            return table, idc, (name or idc), bal, lim
    return None


async def fetch_client_balances(db_path: str) -> List[Dict[str, Any]]:
    """Fetch client balances using heuristics for common schemas.

    Returns list of {id, name, balance, limit} where limit may be None.
    """
    if not db_path:
        return []
    try:
        async with aiosqlite.connect(db_path) as db:
            db.row_factory = aiosqlite.Row
            schema = await _detect_balance_schema(db)
            if not schema:
                return []
            table, idc, namec, balc, limc = schema
            cols = [idc, namec, balc] + ([limc] if limc else [])
            async with db.execute(f"SELECT {', '.join(cols)} FROM {table}") as c:
                out: List[Dict[str, Any]] = []
                async for row in c:
                    balance = float(row[balc]) if row[balc] is not None else 0.0
                    limitv = float(row[limc]) if limc and row[limc] is not None else None
                    out.append({
                        "id": row[idc],
                        "name": row[namec],
                        "balance": balance,
                        "limit": limitv,
                    })
            return out
    except Exception:
        logger.exception("failed to fetch client balances")
        return []


async def monitor_balances(threshold_percent: float = 0.2, min_absolute: Optional[float] = None) -> Dict[str, Any]:
    db_path = os.getenv("DATABASE_PATH", "ai_credits.db")
    min_abs = min_absolute
    if min_abs is None:
        try:
            min_abs = float(os.getenv("MONITOR_MIN_ABSOLUTE", "0")) or None
        except Exception:
            min_abs = None
    rows = await fetch_client_balances(db_path)
    alerts = []
    for r in rows:
        bal = r.get("balance") or 0.0
        lim = r.get("limit")
        pct = (bal / lim) if (lim and lim > 0) else None
        low = False
        if pct is not None:
            low = pct < threshold_percent
        elif min_abs is not None:
            low = bal < min_abs
        if low:
            pct_str = f"{pct:.2%}" if pct is not None else "n/a"
            lim_str = f"limite {lim}" if lim is not None else "sem limite"
            msg = f"{EMOJI['low_balance']} Saldo baixo para {r.get('name') or r.get('id')}: {bal} ({lim_str} | pct={pct_str})"
            await publish_agent_alert("low_balance", msg, meta={"client": r})
            alerts.append({"client": r, "type": "low_balance"})
    return {"checked": len(rows), "alerts": alerts}


# ---------------- API errors monitoring -----------------

def check_api_errors(window_minutes: int = 5, error_rate_threshold: float = 0.2, min_requests: int = 20) -> Dict[str, Any]:
    total = 0
    errors = 0
    since = datetime.utcnow() - timedelta(minutes=window_minutes)
    try:
        with SessionLocal() as db:
            # Fetch recent rows; limit to 500 to reduce load
            q = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(500)
            rows = q.all()
            for r in rows:
                dt = r.data if isinstance(r.data, datetime) else None
                if dt and dt < since:
                    continue
                total += 1
                if isinstance(r.resultado, str) and r.resultado.startswith("5"):
                    errors += 1
    except Exception:
        logger.exception("failed to check api errors")
        return {"total": 0, "errors": 0, "rate": 0.0}
    rate = (errors / total) if total else 0.0
    if total >= min_requests and rate >= error_rate_threshold:
        msg = f"{EMOJI['api_errors']} Erros de API elevados: {errors}/{total} (~{rate:.1%}) nas últimas {window_minutes} min"
        _fire_and_forget(publish_agent_alert("api_errors", msg, meta={"errors": errors, "total": total, "rate": rate}))
    return {"total": total, "errors": errors, "rate": rate}


# ---------------- Celery worker monitoring & auto-healing -----------------

def _autoheal_command() -> Optional[str]:
    return os.getenv("AUTOHEAL_CELERY_CMD") or os.getenv("CELERY_WORKER_CMD")


def _attempt_restart_worker() -> bool:
    cmd = _autoheal_command()
    if not cmd:
        # Avoid noisy warnings on Windows dev when using memory broker
        if not (os.name == "nt" and _is_memory_broker()):
            logger.warning("AUTOHEAL command not configured; set AUTOHEAL_CELERY_CMD")
        return False
    try:
        # Start in background; rely on supervisor in production when possible.
        # On Windows, invoking a .ps1 requires powershell.exe, not cmd.exe.
        if os.name == "nt" and cmd.strip().lower().endswith(".ps1"):
            args = [
                "powershell.exe",
                "-ExecutionPolicy", "Bypass",
                "-NoProfile",
                "-File", cmd,
            ]
            subprocess.Popen(args)
        else:
            subprocess.Popen(cmd, shell=True)
        _fire_and_forget(publish_agent_alert("autoheal", f"{EMOJI['autoheal']} Auto-healing: reiniciando worker", meta={"cmd": cmd}))
        return True
    except Exception:
        logger.exception("failed to restart worker")
        return False


def check_workers() -> Dict[str, Any]:
    # With in-memory broker on Windows, cross-process ping doesn't work; avoid auto-heal noise
    if os.name == "nt" and _is_memory_broker():
        return {"healthy": False, "replies": [], "autoheal": False}
    try:
        replies = celery_app.control.ping(timeout=1.0)  # type: ignore[attr-defined]
    except Exception:
        replies = []
    healthy = bool(replies)
    if not healthy:
        _fire_and_forget(publish_agent_alert("worker_down", f"{EMOJI['worker_down']} Worker Celery indisponível", meta={"replies": replies}, severity="critical"))
        healed = _attempt_restart_worker()
        return {"healthy": False, "replies": replies, "autoheal": healed}
    return {"healthy": True, "replies": replies}


# Celery signal handlers
@task_failure.connect
def _on_task_failure(sender=None, exception=None, **kwargs):  # pragma: no cover - Celery runtime
    try:
        task_name = getattr(sender, "name", str(sender))
        exc_text = str(exception)
        _fire_and_forget(publish_agent_alert("api_errors", f"{EMOJI['api_errors']} Task falhou: {task_name} - {exc_text}", meta={"task": task_name, "error": exc_text}))
    except Exception:
        pass


@worker_ready.connect
def _on_worker_ready(sender=None, **kwargs):  # pragma: no cover - Celery runtime
    try:
        hostname = getattr(sender, "hostname", str(sender))
        _fire_and_forget(publish_agent_alert("worker_up", f"{EMOJI['worker_up']} Worker pronto: {hostname}", meta={"host": hostname}))
    except Exception:
        pass


@worker_shutdown.connect
def _on_worker_shutdown(sender=None, **kwargs):  # pragma: no cover - Celery runtime
    try:
        hostname = getattr(sender, "hostname", str(sender))
        _fire_and_forget(publish_agent_alert("worker_down", f"{EMOJI['worker_down']} Worker finalizado: {hostname}", meta={"host": hostname}, severity="warning"))
        _attempt_restart_worker()
    except Exception:
        pass


# ---------------- Celery tasks -----------------

try:
    # Reuse BaseTask for consistent logging/metrics if available
    from src.worker.tasks import BaseTask  # type: ignore
except Exception:
    from celery import Task as BaseTask  # fallback


@celery_app.task(base=BaseTask, name="src.services.monitoring.monitor_health", bind=True, soft_time_limit=60)
async def monitor_health(self) -> Dict[str, Any]:
    """Periodic task that checks balances, API errors, and worker health."""
    threshold_percent = float(os.getenv("BALANCE_THRESHOLD_PERCENT", "0.2"))
    min_abs_env = os.getenv("MONITOR_MIN_ABSOLUTE")
    min_abs = float(min_abs_env) if (min_abs_env or "").strip() else None

    bal = await monitor_balances(threshold_percent=threshold_percent, min_absolute=min_abs)
    api = check_api_errors()
    workers = check_workers()
    return {"balances": bal, "api": api, "workers": workers}


__all__ = [
    "publish_agent_alert",
    "monitor_balances",
    "check_api_errors",
    "check_workers",
    "monitor_health",
]
