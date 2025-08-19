from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth import get_current_user, User as AuthUser
from src.services.insights_service import InsightsService
from src.core.database import get_db

router = APIRouter()

templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))


def _get_db_path() -> str:
    # Reuse InsightsService db path logic
    svc = InsightsService()
    return svc.db_path


@router.get("/admin/insights", response_class=HTMLResponse)
async def admin_insights(request: Request, current_user: AuthUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Require admin role
    if not getattr(current_user, "is_admin", False):
        raise HTTPException(status_code=403, detail="Admin access required")

    # Prefer the Async SQLAlchemy-backed service when we have an AsyncSession
    if db is not None:
        from src.services.insights_service import InsightsServiceAsync

        svc_async = InsightsServiceAsync(db)
        report = await svc_async.gerar_relatorio_progresso()
    else:
        svc = InsightsService()
        try:
            report = await svc.gerar_relatorio_progresso_async()
        except Exception:
            report = svc.gerar_relatorio_progresso()

    last_logins: List[Dict[str, Any]] = []
    active_last_7_days = 0
    try:
        # Active users in last 7 days using async SQL
        seven_days_ago = (datetime.utcnow() - timedelta(days=7)).isoformat()
        stmt_active = text("SELECT COUNT(DISTINCT user_id) as cnt FROM activities WHERE created_at >= :since")
        result_active = await db.execute(stmt_active, {"since": seven_days_ago})
        row = result_active.first()
        if row is not None:
            # row may be a RowMapping or tuple
            active_last_7_days = int(row[0]) if len(row) > 0 else int(row['cnt'])
        else:
            active_last_7_days = report.get("atividades", {}).get("usuarios_ativos", 0)

        # Last logins (last 10)
        stmt_logins = text("SELECT username, last_login FROM users WHERE last_login IS NOT NULL ORDER BY last_login DESC LIMIT 10")
        result_logins = await db.execute(stmt_logins)
        rows = result_logins.fetchall()
        for r in rows:
            # r could be Row or tuple
            if hasattr(r, "_mapping"):
                mapping = r._mapping
                last_logins.append({"username": mapping.get("username"), "last_login": mapping.get("last_login")})
            else:
                last_logins.append({"username": r[0], "last_login": r[1]})
    except Exception:
        # fallback to service-provided values
        active_last_7_days = report.get("atividades", {}).get("usuarios_ativos", 0)
        ultimo = report.get("resumo_usuarios", {}).get("ultimo_login")
        if ultimo and ultimo.get("usuario"):
            last_logins.append({"username": ultimo.get("usuario"), "last_login": ultimo.get("data")})

    # Prepare chart data
    distribution = report.get("atividades", {}).get("distribuicao_por_tipo", {})
    chart_labels = list(distribution.keys())
    chart_values = list(distribution.values())

    context = {
        "request": request,
        "total_usuarios": report.get("resumo_usuarios", {}).get("total", 0),
        "active_last_7_days": active_last_7_days,
        "chart_labels": chart_labels,
        "chart_values": chart_values,
        "last_logins": last_logins,
        "generated_at": report.get("gerado_em"),
    }

    return templates.TemplateResponse("admin_insights.html", context)
