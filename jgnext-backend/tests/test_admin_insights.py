import pytest
from fastapi.testclient import TestClient
from types import SimpleNamespace

from src.api.main import app
from src.services.insights_service import InsightsService


def test_admin_insights(monkeypatch):
    fake_report = {
        "resumo_usuarios": {"total": 42, "ultimo_login": {"usuario": "admin", "data": "2025-08-18T12:00:00"}},
        "atividades": {"usuarios_ativos": 5, "distribuicao_por_tipo": {"chat": 30, "api": 12}},
        "gerado_em": "2025-08-18T12:00:00",
    }

    # Patch the InsightsService async method to return predictable data
    async def _fake_async(self):
        return fake_report

    # patch the method on the real class object
    monkeypatch.setattr(InsightsService, "gerar_relatorio_progresso_async", _fake_async, raising=True)

    # Fake an admin user
    def _fake_current_user():
        return SimpleNamespace(is_admin=True)

    from src.core.auth import get_current_user

    from src.core.database import get_db

    app.dependency_overrides[get_current_user] = _fake_current_user
    # Force no DB so the route uses InsightsService.gerar_relatorio_progresso_async
    app.dependency_overrides[get_db] = lambda: None

    client = TestClient(app)
    r = client.get("/api/v1/admin/insights")

    assert r.status_code == 200
    body = r.text
    assert "JGNEXT — Admin Insights" in body
    assert "42" in body

    # cleanup
    app.dependency_overrides.pop(get_current_user, None)
    app.dependency_overrides.pop(get_db, None)
