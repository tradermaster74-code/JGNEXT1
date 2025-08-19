# Debug route listing for FastAPI app
import traceback
from pathlib import Path
import sys

base = Path(r"C:\Projeto JGNEXT7")
jb = base / "jgnext-backend"
print('jgnext-backend exists?', jb.exists())

sys.path.insert(0, str(jb))
try:
    from src.api import main as main_mod
    app = getattr(main_mod, 'app')
    print('App loaded, routes:')
    for r in app.routes:
        try:
            methods = getattr(r, 'methods', None)
            name = getattr(r, 'name', None)
            print('ROUTE:', r.path, 'name=', name, 'methods=', sorted(list(methods)) if methods else None)
        except Exception as e:
            print('ERROR printing route', e)
except Exception:
    print('Exception while loading app: writing traceback to routes_debug_full.txt')
    with open('routes_debug_full.txt', 'w', encoding='utf-8') as f:
        traceback.print_exc(file=f)
    print('Wrote routes_debug_full.txt')
