Deploy notes

- Use Docker for reproducible deployment. Build the image locally using `docker build -t jgnext .` and run `docker run -e DATABASE_URL=... -e JWT_SECRET=... -p 8000:8000 jgnext`.
- For Hostinger VPS: either use Docker (if available) or deploy using SSH and run with systemd/uvicorn.
- Keep production secrets out of source code. Use environment variables or Hostinger's dashboard for DB credentials.
- Recommended CI: GitHub Actions pipeline executes tests on PRs; configure `JWT_SECRET` as repository secret.
