Quick test instructions

Run from PowerShell in project root (C:\Projeto JGNEXT7):

# Install dependencies (adjust to your venv)
python -m pip install -r requirements.txt

# Run only the admin insights tests
python -m pytest jgnext-backend/tests/test_admin_insights.py -q
python -m pytest jgnext-backend/tests/test_admin_insights_403.py -q

# Or run the smoke test script
python .\tmp_run_test_client.py

Troubleshooting:
- If imports fail (ModuleNotFoundError for `src.*`), run pytest from the project root or ensure PYTHONPATH includes the repo root.
- If other tests try to call external services, run the single-file pytest commands above to avoid network tests.

Note: the project uses `aiosqlite` for the async insights service. If you installed a minimal set of packages, also run:

python -m pip install aiosqlite

Database schema initialization during tests
-----------------------------------------
The application will attempt to create missing tables automatically at startup when running tests or when the
environment variable `FORCE_INIT_DB=true` is set. This is intended to make running the test-suite locally easier.

To explicitly force DB initialization before running tests:

```powershell
cd 'C:\Projeto JGNEXT7\jgnext-backend'
$env:FORCE_INIT_DB = 'true'
python -m pytest src/api/v1/test_api.py -q -rA | Tee-Object -FilePath ..\test_output_latest.txt
```
