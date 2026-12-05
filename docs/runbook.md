# Operations Runbook — Study Assistant

One-page manual for starting, verifying, and rolling back the containerized Study Assistant.

## 1. Prerequisites
- Docker Engine / Docker Desktop installed and running.
- `.env` file present on the host (copied from `.env.example`, never committed to git or copied into images).

## 2. Start / Update Services
```bash
git pull origin main
docker compose up -d --build
docker compose ps
```
Expected state: `api` is `healthy`, `ui` is `running` on port `8501`.

## 3. Health Checks & Logs
```bash
curl -fs http://localhost:8000/health
# Expected: {"status":"ok","version":"1.0.0"}

docker compose logs -f api
docker compose logs -f ui
```

## 4. Verify Persistent Volume (`assistant-data`)
```bash
docker compose down
docker compose up -d
# Existing feedback and SQLite data in /data/assistant.db remain intact.
# NEVER run `docker compose down -v` in staging/production unless wiping data is intended.
```

## 5. Rollback to Previous Release
Because every release is tagged as an immutable Docker image (e.g., `study-assistant-api:0.8` -> `0.9`), rolling back takes seconds:
```bash
docker compose down
docker run -d --name api -p 8000:8000 --env-file .env -v assistant-data:/data study-assistant-api:0.8
curl -fs http://localhost:8000/health
```
Or check out the previous git tag (`git checkout v0.8-tested`) and run `docker compose up -d --build`.
