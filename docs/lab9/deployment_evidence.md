# Lab 9 — deployment evidence

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | Verified from a fresh `git clone git@github.com:YinceIuCode/assistant_core_lab.git` into `assistant_core_lab_fresh` with `.env` created from `.env.example` (with `DATABASE_URL=sqlite:////data/assistant.db`). Both images (`assistant_core_lab_fresh-api` and `assistant_core_lab_fresh-ui`) built and started via `docker compose up -d --build`. |
| `docker compose ps` shows api healthy | `assistant_core_lab_fresh-api-1` is `Up ... (healthy)` on `0.0.0.0:8000->8000/tcp` and `assistant_core_lab_fresh-ui-1` is `Up` on `0.0.0.0:8501->8501/tcp`. `GET http://localhost:8000/health` returned `{"status":"ok","version":"1.0.0"}`. |
| UI answers a question inside containers | Opened `http://localhost:8501`, asked `"What is the tuition fee per credit?"`, received `"How many credits?"`, and clicked `👍`. Screenshots: [ui_chat_and_feedback_buttons.png](img/ui_chat_and_feedback_buttons.png), [ui_feedback_submitted.png](img/ui_feedback_submitted.png). |
| CI green on the last PR | PR #136 (`feat/lab9-compose`): [CI run #47657811151](https://github.com/YinceIuCode/assistant_core_lab/actions/runs/47657811151) (`completed` / `success`); `main` merge commit `b87d564`: [CI run #47658653710](https://github.com/YinceIuCode/assistant_core_lab/actions/runs/47658653710) (`completed` / `success`). |
| image tags used for this release (e.g. 0.9) | Local Compose build: `assistant_core_lab_fresh-api:latest` (`2d1a2b89ffc4`) & `assistant_core_lab_fresh-ui:latest` (`7c4035848627`); CI tags: `study-assistant-api:${{ github.sha }}` & `study-assistant-ui:${{ github.sha }}` (release tag target `0.9` per `docs/runbook.md`, git tags currently up to `v0.8-tested`). |
| where the secrets live (not in the repo!) | Stored locally in `.env` on the host (copied from `.env.example`), excluded from git via `.gitignore` and from Docker build context via `.dockerignore`, and injected into the `api` container at runtime via `env_file: .env` in `compose.yaml`. |
| (if deployed) public / staging URL | Not deployed to a public/staging server; verified locally via Docker Compose at `http://localhost:8501` (UI) and `http://localhost:8000` (API). |

---

## 1. Fresh Clone & `.env` Setup

Cloned a clean copy of the repository and created `.env` from `.env.example`:

```powershell
git clone git@github.com:YinceIuCode/assistant_core_lab.git "d:\HK4\Computational Thinking\Lab\assistant_core_lab_fresh"
Copy-Item ".env.example" ".env"
```

> [!NOTE]
> `.env.example` defaults to `DATABASE_URL=sqlite:///assistant.db` (for local non-Docker development). Because `compose.yaml` loads `.env` via `env_file: .env`, that value overrides `ENV DATABASE_URL=sqlite:////data/assistant.db` in `Dockerfile` and initially fails under the non-root `appuser` (`sqlite3.OperationalError: unable to open database file` on `/app/assistant.db`). Setting `DATABASE_URL=sqlite:////data/assistant.db` in `.env` directs SQLite to the writable named volume mounted at `/data`.

---

## 2. Build, Health Check & UI Verification

```powershell
docker compose up -d --build
docker compose ps
```

```text
NAME                             IMAGE                          COMMAND                  SERVICE   CREATED          STATUS                    PORTS
assistant_core_lab_fresh-api-1   assistant_core_lab_fresh-api   "uvicorn assistant_a…"   api       10 seconds ago   Up 10 seconds (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
assistant_core_lab_fresh-ui-1    assistant_core_lab_fresh-ui    "streamlit run ui/ap…"   ui        10 seconds ago   Up 4 seconds              0.0.0.0:8501->8501/tcp, [::]:8501->8501/tcp
```

Health endpoint output:

```json
{"status":"ok","version":"1.0.0"}
```

In the Streamlit UI (`http://localhost:8501`), asked `"What is the tuition fee per credit?"`, received `"How many credits?"`, and clicked `👍`:

![UI chat response with feedback buttons](img/ui_chat_and_feedback_buttons.png)

![UI state after submitting positive feedback](img/ui_feedback_submitted.png)

---

## 3. Volume Persistence Verification (`assistant-data`)

Checked recorded feedback before restarting, stopped and removed containers with `docker compose down` (without `-v`), brought them back up with `docker compose up -d`, and verified the feedback record remained intact in `assistant-data`:

```text
=== BEFORE RESTART: GET /v1/feedback ===
{"value":[{"request_id":"31ab81df5faf","rating":1,"comment":null,"id":1,"created_at":"2026-12-06T14:50:39.364916"}],"Count":1}

=== DOCKER COMPOSE DOWN ===
 Container assistant_core_lab_fresh-ui-1 Stopping
 Container assistant_core_lab_fresh-ui-1 Stopped
 Container assistant_core_lab_fresh-ui-1 Removing
 Container assistant_core_lab_fresh-ui-1 Removed
 Container assistant_core_lab_fresh-api-1 Stopping
 Container assistant_core_lab_fresh-api-1 Stopped
 Container assistant_core_lab_fresh-api-1 Removing
 Container assistant_core_lab_fresh-api-1 Removed
 Network assistant_core_lab_fresh_default Removing
 Network assistant_core_lab_fresh_default Removed

=== DOCKER COMPOSE UP -D ===
 Network assistant_core_lab_fresh_default Creating
 Network assistant_core_lab_fresh_default Created
 Container assistant_core_lab_fresh-api-1 Creating
 Container assistant_core_lab_fresh-api-1 Created
 Container assistant_core_lab_fresh-ui-1 Creating
 Container assistant_core_lab_fresh-ui-1 Created
 Container assistant_core_lab_fresh-api-1 Starting
 Container assistant_core_lab_fresh-api-1 Started
 Container assistant_core_lab_fresh-api-1 Waiting
 Container assistant_core_lab_fresh-api-1 Healthy
 Container assistant_core_lab_fresh-ui-1 Starting
 Container assistant_core_lab_fresh-ui-1 Started

=== DOCKER COMPOSE PS ===
NAME                             IMAGE                          COMMAND                  SERVICE   CREATED         STATUS                   PORTS
assistant_core_lab_fresh-api-1   assistant_core_lab_fresh-api   "uvicorn assistant_a…"   api       7 seconds ago   Up 6 seconds (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
assistant_core_lab_fresh-ui-1    assistant_core_lab_fresh-ui    "streamlit run ui/ap…"   ui        7 seconds ago   Up Less than a second    0.0.0.0:8501->8501/tcp, [::]:8501->8501/tcp

=== AFTER RESTART: GET /v1/feedback ===
{"value":[{"request_id":"31ab81df5faf","rating":1,"comment":null,"id":1,"created_at":"2026-12-06T14:50:39.364916"}],"Count":1}

=== VOLUME CHECK ===
DRIVER    VOLUME NAME
local     assistant_core_lab_fresh_assistant-data
-rw-r--r-- 1 appuser appuser 40960 Dec  6 14:50 /data/assistant.db
```

Direct SQLite query inside the restarted `api` container (`sqlite3.connect('/data/assistant.db')`):

```text
[(1, '31ab81df5faf', 1, None, '2026-12-06 14:50:39.364916')]
```
