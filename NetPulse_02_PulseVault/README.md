# NetPulse 02 PulseVault

A full-stack NetPulse network operations dashboard. This folder is a standalone capstone stage.

## Stack
- Frontend: React + Vite
- Backend: Python 3.11+, FastAPI, Pydantic
- Storage: SQLite + SQLAlchemy 2.x (persists in backend/netpulse.db)
- Observability: SQLite transactions with request-scoped sessions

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


## Persistence and transactions
The request-scoped `get_session()` dependency owns commit/rollback/close. Repository methods stage changes only; device status and its offline alert are saved in one transaction. Tests should use isolated temporary databases; do not point tests at `netpulse.db`. `netpulse.db` is ignored by Git.

Uvicorn is the ASGI server and FastAPI is the ASGI application. The simulated probe demonstrates async I/O. Database routes are synchronous so SQLAlchemy work runs in FastAPI's threadpool rather than blocking the event loop. WSGI is the older synchronous interface.
