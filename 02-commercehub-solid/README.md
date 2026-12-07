# CommerceHub — SOLID & Design Patterns
A standalone refactored version of CommerceHub. It preserves `POST /orders` (201), `GET /orders` (200), and `GET /health` (200), and introduces a repository Protocol plus FastAPI dependency injection.

Run backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
Run frontend: `cd frontend && npm install && npm run dev`
