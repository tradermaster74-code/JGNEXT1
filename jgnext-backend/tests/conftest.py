import os
import pytest
from fastapi.testclient import TestClient

# Ensure the app runs in test mode so DB fallback and init are enabled
os.environ.setdefault("JGNEXT_ENV", "test")


@pytest.fixture(scope="session")
def client():
    # Import here so environment variables are set before app import
    from src.api.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def disable_redis_and_cache(monkeypatch):
    """Replace redis client and cache helpers with in-memory no-op versions.

    This ensures tests don't require a running Redis instance and the
    InsightsService cache decorator won't attempt to call redis.
    """
    try:
        import src.core.cache as cache_mod

        _store = {}

        def fake_set_cache(key, value, ttl=3600):
            _store[key] = value
            return True

        def fake_get_cache(key):
            return _store.get(key)

        monkeypatch.setattr(cache_mod, "set_cache", fake_set_cache)
        monkeypatch.setattr(cache_mod, "get_cache", fake_get_cache)
    except Exception:
        # If cache module missing, ignore
        pass

    # Prevent real Redis client creation if module attempts import at load
    monkeypatch.setenv("REDIS_HOST", "localhost")
    monkeypatch.setenv("REDIS_PORT", "6379")

    yield

# Conftest para testes REST: importa apenas o app FastAPI correto
import sys, os
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

def pytest_configure(config):
    pass
"""
Example tests configuration
"""
import pytest
from fastapi.testclient import TestClient


from src.api.main import app

@pytest.fixture
def client():
    """
    Create a test client for FastAPI app
    """
    return TestClient(app)
