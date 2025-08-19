# Script to list FastAPI routes
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

# Load the FastAPI app by filepath (project contains a dash in folder name)
base = Path(r"C:\Projeto JGNEXT7")
main_path = base / "jgnext-backend" / "src" / "api" / "main.py"
if not main_path.exists():
    raise SystemExit(f"cannot find {main_path}")
mod = SourceFileLoader("jgnext_main", str(main_path)).load_module()
app = getattr(mod, "app")

for r in app.routes:
    methods = getattr(r, 'methods', None)
    if methods:
        print(sorted(list(methods)), r.path)
