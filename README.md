# Cisco Training Phases — Full-stack labs

Three independent full-stack applications built from the training briefs. Each project has a React/Vite frontend and a Python/FastAPI backend.

## Projects

1. `01-commercehub-layered` — layered order management API and React order console.
2. `02-commercehub-solid` — order workflow demonstrating SRP, a repository Protocol, dependency inversion and FastAPI dependency injection.
3. `03-netpulse` — network-device inventory, SQLite persistence, offline alerts and structured request tracing.

## Stack

- Backend: Python 3.11+, FastAPI, Pydantic, Uvicorn, SQLAlchemy, pytest
- Frontend: React, Vite, JavaScript, CSS
- Storage: in-memory for the two CommerceHub teaching projects; SQLite for NetPulse
- Observability: structlog JSON events and X-Request-ID correlation in NetPulse

## Run a project

Open a terminal in the selected project folder.

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

API docs: `http://127.0.0.1:8000/docs`

### Frontend (second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite (usually `http://localhost:5173`). Each frontend uses `/api` and Vite proxies it to the FastAPI backend at port 8000.

## NetPulse extras

From `03-netpulse/backend`, run `python -m pytest -q`, `python -m examples.async_probe_demo` and `python -m examples.sqlite_crud_demo`. NetPulse tests use isolated temporary SQLite databases. The live `netpulse.db` is local-only and ignored by Git.

NetPulse records one alert only when a device transitions from online to offline. Its probe endpoint is simulated and never contacts real network equipment.

## Notes

These are educational modular-monolith labs, not production monitoring or commerce platforms. The separate `NetPulse/` folder is retained as the Hands-on 2 in-memory backend baseline; the full-stack Hands-on 2–4 implementation is in `03-netpulse/`.
