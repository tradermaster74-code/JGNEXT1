import os
import sys
from importlib.machinery import SourceFileLoader

# Ensure dependencies are available in your environment (fastapi, requests, starlette)
# Set a lightweight DB for test
os.environ.setdefault('DATABASE_URL', 'sqlite+aiosqlite:///./jgnext_test.db')

# Path to the backend FastAPI module we integrated
module_path = r"c:\Projeto JGNEXT6\jgnext-backend\src\api\main.py"
loader = SourceFileLoader('jgnext_test_app', module_path)
mod = loader.load_module()
app = getattr(mod, 'app')

# Use TestClient to call the /metrics endpoint
from starlette.testclient import TestClient
client = TestClient(app)
resp = client.get('/metrics')
print('status', resp.status_code)
print(resp.text[:1000])
