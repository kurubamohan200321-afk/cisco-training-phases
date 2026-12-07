# NetPulse 01 PulseCore

A full-stack NetPulse network operations dashboard. This folder is a standalone capstone stage.

## Stack
- Frontend: React + Vite
- Backend: Python 3.11+, FastAPI, Pydantic
- Storage: In-memory repository (resets when the API process restarts)
- Observability: Typed repository contract, collection summary and simulated asyncio probe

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
```

