import pytest
from types import SimpleNamespace
from fastapi.testclient import TestClient

from src.api.main import app


def test_admin_insights_forbidden(monkeypatch):
    # Fake a non-admin user (sync)
    def _fake_current_user():
        return SimpleNamespace(is_admin=False)

    from src.core.auth import get_current_user
    from src.core.database import get_db

    app.dependency_overrides[get_current_user] = _fake_current_user
    app.dependency_overrides[get_db] = lambda: None

    client = TestClient(app)
    r = client.get("/api/v1/admin/insights")

    assert r.status_code == 403

    app.dependency_overrides.pop(get_current_user, None)
    app.dependency_overrides.pop(get_db, None)
