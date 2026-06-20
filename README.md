# DeviceGuard AI Backend

Enterprise FastAPI backend for DeviceGuard AI.

## Features

- JWT authentication with register, login, refresh, profile, logout
- Role-based access for Admin, IT Manager, Engineer, Viewer
- Device CRUD
- Telemetry ingestion and history
- Prediction orchestration against the AI engine
- Alerts, maintenance, notifications, AI insights, and root cause APIs
- WebSocket realtime events
- PostgreSQL, SQLAlchemy, Alembic, Redis-ready configuration
- Prometheus metrics, health checks, CORS, security headers, rate limiting
- Docker and Docker Compose
- Pytest API tests

## Run Locally

```bash
cd deviceguard-ai-backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

Open:

```text
http://localhost:8080/docs
```

## Docker

```bash
docker compose up --build
```

## Environment

Copy `.env.example` to `.env` and change secrets before production.

## Frontend Integration

Set your frontend API base URL to:

```text
http://localhost:8080/api/v1
```

Set websocket URL to:

```text
ws://localhost:8080/ws
```

The prediction endpoint calls the AI engine at `AI_ENGINE_URL`, defaulting to:

```text
http://localhost:8000
```
