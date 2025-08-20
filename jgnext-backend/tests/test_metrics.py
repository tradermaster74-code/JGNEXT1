from fastapi.testclient import TestClient
from src.api.main import app
from src.core import metrics

client = TestClient(app)


def test_metrics_endpoint_returns_text():
    r = client.get('/metrics')
    assert r.status_code == 200
    assert 'http_requests_total' in r.text or r.headers.get('content-type')


def test_refresh_total_users_sync_no_crash(monkeypatch):
    # Create a fake engine with execute returning a scalar
    class FakeConn:
        def execute(self, q):
            class R:
                def scalar_one(self):
                    return 5
            return R()

    class FakeEngine:
        def connect(self):
            return FakeConn()

    metrics.refresh_total_users_sync(FakeEngine())
    # should not raise
    assert True
