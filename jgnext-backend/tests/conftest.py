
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
