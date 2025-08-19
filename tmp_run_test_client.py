import asyncio
import sys
from pathlib import Path
from httpx import AsyncClient
from types import SimpleNamespace

# Ensure project root is on sys.path so imports like `src.*` resolve
ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT
BACKEND_DIR = REPO_ROOT / "jgnext-backend" / "src"
# Ensure repo root is on sys.path so imports like `src.*` resolve
if REPO_ROOT not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
# Also add jgnext-backend/src so backend modules are importable as `src.*`
if BACKEND_DIR.exists() and str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from src.api.main import app

async def main():
    print('starting')
    # monkeypatch-like overrides
    from src.core.auth import get_current_user
    async def _fake_current_user():
        return SimpleNamespace(is_admin=True)
    app.dependency_overrides[get_current_user] = _fake_current_user

    # patch InsightsService async method
    from src.services.insights_service import InsightsService
    async def _fake_async(self):
        return {
            "resumo_usuarios": {"total": 42, "ultimo_login": {"usuario": "admin", "data": "2025-08-18T12:00:00"}},
            "atividades": {"usuarios_ativos": 5, "distribuicao_por_tipo": {"chat": 30, "api": 12}},
            "gerado_em": "2025-08-18T12:00:00",
        }
    InsightsService.gerar_relatorio_progresso_async = _fake_async

    try:
        async with AsyncClient(app=app, base_url='http://testserver') as ac:
            r = await ac.get('/api/v1/admin/insights')
            print('status', r.status_code)
            print(r.text[:1000])
    except Exception as e:
        import traceback

        print('EXCEPTION in client: ', str(e))
        traceback.print_exc()

    app.dependency_overrides.pop(get_current_user, None)

asyncio.run(main())
