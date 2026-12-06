# Deployment Runbook

## 1. Overview

This runbook describes how to configure, start, monitor, troubleshoot, and roll back the Study Assistant application using Docker Compose.

The application consists of two services:

| Service | Description | Port |
|---|---|---|
| `api` | Backend API service | `8000` |
| `ui` | Streamlit user interface | `8501` |

Docker Compose manages both services and connects them through an internal network.

The API uses a named Docker volume (`assistant-data`) to persist application data across container restarts and replacements.

## 2. Prerequisites

Ensure the deployment machine has:

- Docker Engine installed and running.
- Docker Compose v2 available (`docker compose`).
- Git installed.
- Access to the project repository.

Verify the installation:

```bash
docker --version
docker compose version
```

## 3. Configuration

### 3.1 Environment Variables

The API service loads environment variables from a `.env` file located in the project root.

Create the configuration file:

```bash
cp .env.example .env
```

Edit `.env` and provide the required configuration values:

```bash
nano .env
```

**Important security requirements:**

- Never commit `.env` to the Git repository.
- Never copy `.env` into Docker images.
- Ensure `.env` is listed in `.dockerignore`.
- Do not expose secret values in logs or documentation.
- Environment variables are injected at container runtime through Docker Compose's `env_file` configuration.

The UI receives its API address through:

```yaml
ASSISTANT_API_URL: http://api:8000
```

Do not change this to `localhost:8000`. Within the Compose network, services communicate using their service names.

### 3.2 Persistent Storage

The API stores persistent application data in `/data`.

Docker Compose mounts the named volume:

```yaml
volumes:
  - assistant-data:/data
```

The volume survives container recreation and ordinary `docker compose down` operations.

**Warning:** Running `docker compose down -v` removes the named volume and deletes the persistent application data.

## 4. Deployment

### 4.1 Start the Application

Build the images and start both services:

```bash
docker compose up --build -d
```

The `-d` flag runs containers in the background.

### 4.2 Verify Container Status

Check the status of both services:

```bash
docker compose ps
```

The API should eventually report `healthy`.

The UI starts after the API passes its health check.

### 4.3 Access the Application

| Component | URL |
|---|---|
| API | http://localhost:8000 |
| API Health Check | http://localhost:8000/health |
| UI | http://localhost:8501 |

Open the UI in a browser:

```text
http://localhost:8501
```

## 5. Health Checks and Monitoring

### 5.1 API Health Check

The API container has a Docker health check that periodically requests:

```text
http://127.0.0.1:8000/health
```

Configuration:

| Parameter | Value |
|---|---|
| Interval | 30 seconds |
| Timeout | 3 seconds |
| Retries | 3 |
| Start period | 10 seconds |

Check the endpoint manually:

```bash
curl -f http://localhost:8000/health
```

A successful response should return HTTP status `200`.

### 5.2 Monitor Container Health

```bash
docker compose ps
```

Possible API health states:

- `starting`: Initial health-check period.
- `healthy`: Health check succeeded.
- `unhealthy`: Health checks repeatedly failed.

### 5.3 View Logs

View logs from all services:

```bash
docker compose logs
```

Follow API logs:

```bash
docker compose logs -f api
```

Follow UI logs:

```bash
docker compose logs -f ui
```

Display the most recent 100 lines:

```bash
docker compose logs --tail=100
```

## 6. Shutdown and Restart

### 6.1 Stop the Application

```bash
docker compose stop
```

This stops containers without removing them.

### 6.2 Restart the Application

```bash
docker compose restart
```

### 6.3 Stop and Remove Containers

```bash
docker compose down
```

This removes containers and the Compose network but preserves the `assistant-data` volume.

**Do not use the following command unless you intentionally want to delete persistent application data:**

```bash
docker compose down -v
```

## 7. Troubleshooting

| Problem | Possible Cause | Resolution |
|---|---|---|
| API container is unhealthy | API failed to start or `/health` is unavailable | Inspect API logs and verify the health endpoint |
| UI cannot reach API | Incorrect API address | Ensure `ASSISTANT_API_URL` is `http://api:8000` |
| Port already allocated | Another process uses port 8000 or 8501 | Stop the conflicting process or change the host port |
| Missing environment variables | `.env` is missing or incorrectly configured | Check the project-root `.env` file |
| Database permission denied | Incorrect permissions on `/data` | Verify the Dockerfile grants the application user write access |
| Application data disappears | Volume was removed | Avoid `docker compose down -v` |
| Build fails | Missing dependencies or invalid Dockerfile | Review Docker build output and dependency files |

Useful diagnostic commands:

```bash
docker compose ps
docker compose logs --tail=100 api
docker compose logs --tail=100 ui
docker inspect $(docker compose ps -q api)
```

## 8. Rollback Procedure

If a deployment introduces a critical issue, revert to the previous known-good application version.

### 8.1 Identify the Previous Stable Version

Find the last known-good Git commit:

```bash
git log --oneline -10
```

### 8.2 Restore the Previous Version

Check out the previous stable commit:

```bash
git checkout <previous-stable-commit>
```

Ensure the deployment configuration and `.env` are available.

### 8.3 Rebuild and Restart

Rebuild the application using the restored source code:

```bash
docker compose up --build -d
```

### 8.4 Verify the Rollback

Check service status:

```bash
docker compose ps
```

Verify API health:

```bash
curl -f http://localhost:8000/health
```

Open the UI and confirm the application works as expected.

**Note:** The named `assistant-data` volume is preserved during this procedure. Rolling back application code does not automatically reverse database schema or data migrations.

After verifying the rollback, return to the deployment branch or the intended Git revision before continuing development.

## 9. Security Checklist

Before deploying or publishing a release, verify:

- [ ] `.env` is excluded through `.dockerignore`.
- [ ] `.env` is not tracked by Git.
- [ ] Dockerfiles do not copy `.env` into images.
- [ ] Secrets are injected at runtime.
- [ ] API and UI containers start successfully.
- [ ] API health check reports healthy.
- [ ] Persistent data is stored in `assistant-data`.
- [ ] Rollback instructions have been reviewed.

## 10. Quick Reference

| Operation | Command |
|---|---|
| Build and start | `docker compose up --build -d` |
| Check status | `docker compose ps` |
| View all logs | `docker compose logs` |
| Follow API logs | `docker compose logs -f api` |
| Check API health | `curl -f http://localhost:8000/health` |
| Restart services | `docker compose restart` |
| Stop services | `docker compose stop` |
| Remove containers | `docker compose down` |

---

**Deployment principle:** Keep secrets outside Docker images, persist application data using named volumes, monitor service health, and maintain a known-good version for rollback.
