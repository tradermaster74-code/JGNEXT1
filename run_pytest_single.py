import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

ret = pytest.main(["-q", "-s", "jgnext-backend/tests/test_admin_insights.py::test_admin_insights"])
print("PYTEST_EXIT:", ret)
