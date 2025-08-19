from pathlib import Path
import sys
import json

base = Path(r"C:\Projeto JGNEXT7")
src = base / "jgnext-backend" / "src"
print('src exists?', src.exists())
sys.path.insert(0, str(src))

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

endpoints = [
    ("GET", "/users/", {}),
    ("GET", "/api/v1/users", {}),
    ("POST", "/api/v1/users", {"email": "debug@example.com", "password": "x"}),
    ("GET", "/activities/", {}),
    ("GET", "/api/v1/activities", {}),
    ("POST", "/api/v1/activities", {"name":"debug","description":"d"}),
    ("GET", "/insights/", {}),
    ("GET", "/api/v1/insights", {}),
]

for method, path, payload in endpoints:
    try:
        if method == 'GET':
            r = client.get(path)
        else:
            r = client.post(path, json=payload)
        print('---', method, path, '->', r.status_code)
        print(r.headers.get('content-type'))
        text = r.text
        # try pretty print json
        try:
            print(json.dumps(r.json(), indent=2, ensure_ascii=False))
        except Exception:
            print(repr(text))
    except Exception as e:
        print('ERROR calling', path, e)
