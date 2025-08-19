import sys
from pathlib import Path

# Ensure backend package dir is importable (jgnext-backend folder)
repo_root = Path(__file__).resolve().parent
backend_path = repo_root / "jgnext-backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

import traceback
try:
    # Now import TestClient and app
    try:
        from starlette.testclient import TestClient
    except Exception:
        print("starlette/testclient not available; install starlette or fastapi")
        raise

    # Try importing the app from known module locations
    app = None
    candidates = [
        "src.api.main",          # jgnext-backend/src/api/main.py
        "app.main",             # jgnext-backend/app/main.py
        "src.main",             # jgnext-backend/src/main.py
    ]
    for mod in candidates:
        try:
            m = __import__(mod, fromlist=["app"])  # type: ignore
            app = getattr(m, "app", None)
            if app is not None:
                print(f"Found app in module: {mod}")
                break
        except Exception as e:
            print(f"Import {mod} failed: {e}")
            continue

    if app is None:
        print("Failed to import FastAPI app from known locations:", candidates)
        raise SystemExit(1)

    client = TestClient(app)
    resp = client.get("/metrics")
    print("status_code:", resp.status_code)
    text = resp.text
    print(text.splitlines()[:20])

    # quick checks
    print("contains http_requests_total:", "http_requests_total" in text)
    print("contains jgnext_total_usuarios:", "jgnext_total_usuarios" in text)
except Exception:
    traceback.print_exc()
