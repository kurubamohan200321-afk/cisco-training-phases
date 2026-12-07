# NetPulse — Network Monitoring Dashboard

NetPulse is a full-stack educational network-device inventory and monitoring dashboard.

- **Frontend:** React + Vite
- **Backend:** Python 3.11+, FastAPI, Uvicorn
- **Persistence:** SQLite through SQLAlchemy 2.x
- **Observability:** structlog JSON events and request-ID tracing
- **Tests:** pytest + FastAPI TestClient + isolated temporary SQLite databases

## Features

- Register, list and retrieve routers, switches and servers
- Update device status and create exactly one alert on an online-to-offline transition
- Persistent device and alert records across server restarts
- Device summary with totals, status counts and sorted unique device types
- Deterministic asynchronous probe simulation; it does not contact real devices or mutate status
- Centralized 404/409 domain errors and FastAPI/Pydantic 422 validation
- JSON application logs with INFO/WARNING/ERROR levels, request correlation and secret redaction
- Request ID returned in the `X-Request-ID` response header

## Run locally

Terminal 1 — backend:

```bash
cd 03-netpulse/backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Terminal 2 — frontend:

```bash
cd 03-netpulse/frontend
npm install
npm run dev
```

Open the React dashboard at http://localhost:5173 and Swagger at http://127.0.0.1:8000/docs.

The Vite development server proxies `/api` requests to FastAPI on port 8000. SQLite creates `netpulse.db` in the backend working directory; keep it local and out of Git.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/devices` | Register a device (201; duplicate ID 409) |
| GET | `/devices` | List devices |
| GET | `/devices/{device_id}` | Retrieve a device (404 if missing) |
| PATCH | `/devices/{device_id}/status` | Update status and record an offline-transition alert |
| GET | `/devices/summary` | Counts and sorted device types |
| GET | `/devices/{device_id}/probe` | Simulated asynchronous probe |
| GET | `/alerts` | List persisted alerts |

The simulated probe waits asynchronously and always returns a deterministic simulated result. It never pings a physical device, changes stored status or creates alerts.

## Tests and demos

From `03-netpulse/backend`:

```bash
python -m pytest -q
python -m examples.async_probe_demo
python -m examples.sqlite_crud_demo
```

Tests use temporary SQLite databases and override the same `get_session` dependency used by API routes. They do not touch the live `netpulse.db`.

## Logging and request tracing

Every HTTP response includes `X-Request-ID`. A caller-supplied value is accepted only when it is 1–64 characters containing letters, numbers, underscores or hyphens; otherwise NetPulse generates a UUID. The request ID identifies one HTTP request, while `device_id` identifies a business entity.

Application events are JSON records with fields such as `event`, `level`, `timestamp`, `request_id` and `device_id`. INFO records describe successful operations, WARNING records describe handled domain errors, and ERROR records capture unexpected failures. The redaction processor masks exact case-insensitive keys `password`, `token`, `api_key`, `authorization` and `secret`. This is only a safety net: never log request bodies, credentials, personal data or nested sensitive structures.

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports asynchronous endpoints such as the simulated probe. The probe route performs a short synchronous SQLAlchemy lookup before awaiting the simulated I/O; this is a small-lab trade-off. WSGI is the older synchronous Python web-server interface and does not provide the same native async request model.

## Data and transaction behavior

A request-scoped SQLAlchemy session owns the transaction. It commits once after successful request handling and rolls back on exceptions. A device status change and its corresponding offline alert are staged in the same transaction, so both persist or neither does. The local SQLite database survives application restarts.
