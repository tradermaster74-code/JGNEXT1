"""
Insights report endpoint for JGNEXT API (JWT required, i18n, consistent JSON).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from src.core.auth import get_current_user
from src.core.i18n import translate
from src.services.insights_service import InsightsService
from src.models.db import SessionLocal
from sqlalchemy.orm import Session

router = APIRouter(prefix="/insights", tags=["insights"])

# Response helper
def json_response(status_code, message, data=None):
    return {"status": status_code, "message": message, "data": data}

TRANSLATIONS = {
    "insights.get.success": {"pt": "Relatório gerado com sucesso", "en": "Report generated successfully"},
    "insights.get.error": {"pt": "Erro ao gerar relatório", "en": "Error generating report"},
}

def translate(key, request):
    lang = request.headers.get("Accept-Language", "pt")[:2]
    return TRANSLATIONS.get(key, {}).get(lang, key)

@router.get("/", response_model=dict)
async def get_insights(request: Request, user=Depends(get_current_user)):
    try:
        db: Session = SessionLocal()
        svc = InsightsService(db)
        report = await svc.gerar_relatorio_progresso_async()
        msg = translate("insights.get.success", request)
        return json_response(200, msg, report)
    except Exception as e:
        msg = translate("insights.get.error", request)
        return json_response(500, msg, None)


@router.get("")
async def get_insights_no_slash(request: Request, user=Depends(get_current_user)):
    return await get_insights(request, user)
