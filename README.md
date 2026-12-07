<<<<<<< HEAD
# Cisco Training Phases — Full-stack labs

Three independent full-stack applications built from the supplied training briefs. Each folder contains its own Python/FastAPI backend and React/Vite frontend.

## Projects

1. `01-commercehub-layered` — layered order management API and React order console.
2. `02-commercehub-solid` — the same customer-facing order workflow refactored with SRP, a repository Protocol, dependency inversion and FastAPI `Depends`.
3. `03-netpulse` — device inventory, status updates and one-time online-to-offline alerts.

## Stack
- Backend: Python 3.11+, FastAPI, Pydantic, Uvicorn, pytest
- Frontend: React, Vite, JavaScript, CSS
- Storage: in-memory, matching the lab briefs (data resets when the backend restarts)

## Run a project
Open a terminal in the selected project folder.

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs: `http://127.0.0.1:8000/docs`

### Frontend (second terminal)
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (usually `http://localhost:5173`).

Each frontend uses `/api` and Vite proxies it to its sibling FastAPI backend at port 8000.

## Tests
From each project's `backend` folder, install requirements and run:
```bash
python -m pytest -q
```

## Notes
- These are educational modular-monolith labs, not production network-monitoring or commerce platforms.
- NetPulse does not ping real devices. It records user-managed device states only.
- The APIs intentionally preserve the documented endpoint paths, status codes and validation behavior.
=======
# Cisco Training Projects

Three independent full-stack training projects: CommerceHub layered architecture, CommerceHub SOLID/design patterns, and NetPulse network monitoring.
>>>>>>> e7517a107ac3153e4548d90da92dd23bad5dbea6
