import io
import sys
import pytest

buf = io.StringIO()
old_out = sys.stdout
old_err = sys.stderr
code = None
try:
    sys.stdout = buf
    sys.stderr = buf
    """
    Moved to `jgnext-backend/dev/`.
    """
    code = pytest.main(['-q','-rA','src/api/v1/test_api.py'])
finally:
    sys.stdout = old_out
    sys.stderr = old_err

out = buf.getvalue()
with open(r'C:\Projeto JGNEXT7\test_run_output.txt','w',encoding='utf8') as f:
    f.write(out)
    f.write('\nEXIT_CODE:')
    f.write(str(code))

print('wrote test_run_output.txt, exit code', code)
