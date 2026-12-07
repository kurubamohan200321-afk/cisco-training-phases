# CommerceHub — Layered Architecture
Order-management lab with a React console and a layered FastAPI backend. API contract: `GET /health`, `POST /orders` (201), `GET /orders` (200). In-memory orders reset on restart.

Run backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
Run frontend: `cd frontend && npm install && npm run dev`
