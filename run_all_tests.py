import sys
import os
import io
import pytest

# Ensure jgnext-backend is on path so `src` package imports work
repo_root = os.path.dirname(__file__)
backend = os.path.join(repo_root, 'jgnext-backend')
if backend not in sys.path:
    sys.path.insert(0, backend)

buf = io.StringIO()
code = None
try:
    # capture stdout/stderr
    _out = sys.stdout
    _err = sys.stderr
    sys.stdout = buf
    sys.stderr = buf
    # run pytest for the v1 tests (path under jgnext-backend)
    abs_test = os.path.join(repo_root, 'jgnext-backend', 'src', 'api', 'v1', 'test_api.py')
    code = pytest.main(['-q','-rA', abs_test])
finally:
    sys.stdout = _out
    sys.stderr = _err

out = buf.getvalue()
with open(os.path.join(repo_root, 'test_run_output.txt'), 'w', encoding='utf8') as f:
    f.write(out)
    f.write('\nEXIT_CODE: ' + str(code))

print('wrote test_run_output.txt, exit code', code)
