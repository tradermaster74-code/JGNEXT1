import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from types import SimpleNamespace
from src.core.auth import get_current_user
app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1, is_admin=True)
client = TestClient(app)

@pytest.mark.parametrize("lang,msg", [
    ("pt", "Relatório gerado com sucesso"),
    ("en", "Report generated successfully"),
])
def test_get_insights_multilang(monkeypatch, lang, msg):
    # Mock InsightsService
    class FakeSvc:
        async def gerar_relatorio_progresso_async(self):
            return {"total": 42}
    # Patch the class __init__ and the async method using full dotted attribute paths
    monkeypatch.setattr("src.services.insights_service.InsightsService.__init__", lambda self, db=None: None)
    monkeypatch.setattr(
        "src.services.insights_service.InsightsService.gerar_relatorio_progresso_async",
        lambda self: FakeSvc().gerar_relatorio_progresso_async()
    )
    r = client.get("/insights", headers={"Accept-Language": lang})
    assert r.status_code == 200
    assert r.json()["message"] == msg
    assert r.json()["data"]["total"] == 42
