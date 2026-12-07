# NetPulse 03 PulseTrace

A full-stack NetPulse network operations dashboard. This folder is a standalone capstone stage.

## Stack
- Frontend: React + Vite
- Backend: Python 3.11+, FastAPI, Pydantic
- Storage: SQLite + SQLAlchemy 2.x (persists in backend/netpulse.db)
- Observability: Structured JSON logs, safe X-Request-ID middleware and sensitive-key redaction

## Run locally
Open two terminals.

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Set `VITE_API_URL` in `frontend/.env` if the API is hosted elsewhere.

## Features
- Register network devices and view device inventory
- Online/offline status updates
- One alert per online-to-offline transition (repeated offline updates do not duplicate alerts)
- Device summary with total, online, offline and unique device types
- Deterministic asynchronous simulated probe that does not change saved status
- Responsive React dashboard with search, summary cards and recent alerts
- FastAPI Swagger documentation at `/docs`

## API routes
- `GET /health`
- `POST /devices` (201; duplicate IDs return 409)
- `GET /devices`
- `GET /devices/summary`
- `GET /devices/{device_id}` (404 when missing)
- `PATCH /devices/{device_id}/status` (422 for invalid payloads)
- `GET /devices/{device_id}/probe`
- `GET /alerts`

## Tests and demos
```bash
cd backend
python -m pytest -q
python -m examples.async_probe_demo
python -m examples.sqlite_crud_demo
```

## Request tracing and safe logs
Every response includes `X-Request-ID`. A safe incoming value (1–64 letters, numbers, `_` or `-`) is reused; invalid or missing values are replaced with a generated ID. JSON application events include `request_id`, event name, level and ISO timestamp. `request_completed` records method, path, status and duration. Use the same request ID to correlate `device_status_changed`, `offline_alert_created` and completion events.

Sensitive exact field names (`password`, `token`, `api_key`, `authorization`, `secret`) are redacted case-insensitively. This is only a safety net: never log request bodies, personal data, credentials, connection URLs or nested secrets. INFO describes normal business events, WARNING records handled domain errors, and ERROR records unexpected failures.

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports async endpoints such as the simulated probe. This beginner implementation uses synchronous SQLAlchemy routes for database access, allowing FastAPI to run them in its threadpool rather than blocking an async event loop. WSGI is the older synchronous Python web-server interface.
