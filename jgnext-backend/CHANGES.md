Changelog - automated edits for tests and API v1

- 2025-08-19: Add automated DB init for test/dev via `init_db()` in `src/models/db.py`.
- 2025-08-19: Call `init_db()` conditionally at FastAPI startup when running under pytest or when `FORCE_INIT_DB=true`.
- 2025-08-19: Add `src/api/v1/auth.py` exposing `POST /api/v1/login` to match test flow.
- 2025-08-19: Make `POST /api/v1/users` publicly callable to allow test user creation before login.
- 2025-08-19: Ensure v1 endpoints return standardized JSON {status,message,data} and i18n messages for pt/en.
- 2025-08-19: Add `run_all_tests.py` and helper scripts to capture test output programmatically.

Notes:
- The automatic DB init is intended for developer convenience and CI; consider limiting it to test environments.
- Consider consolidating routes to a single prefix (`/api/v1`) in future work.
