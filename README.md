<<<<<<< HEAD
# ArchiCompare — Monolith vs Microservices

A runnable learning/portfolio project that implements the same small commerce API in two ways:
- **Monolith:** one FastAPI application with auth, products, orders and simulated payments.
- **Microservices:** API Gateway plus independently runnable Auth, Product, Order and Payment services.
- **Frontend:** React + Vite dashboard with an architecture switch, product/order workflows, health checks and API timing.

> Payments are deliberately simulated. Do not use this project to process real payments or store real customer data.

## Requirements
- Docker + Docker Compose (recommended), or Python 3.11+ and Node.js 20+
- Ports 5173, 8000–8004, 5432 available

## Run everything
```bash
cp .env.example .env
docker compose up --build
```
Open:
- Frontend: http://localhost:5173
- Monolith Swagger: http://localhost:8005/docs
- API Gateway Swagger: http://localhost:8000/docs
- Auth service: http://localhost:8001/docs
- Product service: http://localhost:8002/docs
- Order service: http://localhost:8003/docs
- Payment service: http://localhost:8004/docs

The React app calls port 8005 in Monolith mode and port 8000 in Microservices mode.

## Demo flow
1. Register an account or use the demo account: `demo@archicompare.dev` / `DemoPass123!`
2. Switch between **Monolith** and **Microservices** in the top bar.
3. Create products, place orders and inspect API latency.
4. Open Service Health and use the gateway's controlled failure toggle to mark a service unavailable, then restore it.

## Architecture
### Monolith
`React → FastAPI Monolith → SQLite`

The monolith uses one application and one SQLite database file. It is intentionally modular internally.

### Microservices
`React → API Gateway → Auth / Product / Order / Payment services`

Each service has its own SQLite database file in the `./data` volume. The gateway proxies requests and exposes service health/failure controls. Order service calls Product and Payment services over HTTP.

## API highlights
- `POST /api/auth/register`, `POST /api/auth/login`
- `GET|POST /api/products`, `GET|PUT|DELETE /api/products/{id}`
- `GET|POST /api/orders`, `GET /api/orders/{id}`
- `GET /health`
- Gateway: `GET /gateway/health`, `POST /gateway/failure/{service}/{state}`

Login returns a bearer token. Product and order routes accept it as an optional bearer token in this demo; registration/login are functional but this is not production-grade authorization.

## Local development (without Docker)
Run each backend from the repository root with `PYTHONPATH=.`:
```bash
pip install -r requirements.txt
uvicorn backend.monolith.main:app --port 8005 --reload
```
For microservices, start each service in a separate terminal:
```bash
uvicorn backend.services.auth.main:app --port 8001 --reload
uvicorn backend.services.products.main:app --port 8002 --reload
uvicorn backend.services.orders.main:app --port 8003 --reload
uvicorn backend.services.payments.main:app --port 8004 --reload
uvicorn backend.gateway.main:app --port 8000 --reload
```
Then:
=======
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

>>>>>>> 35059b4b685f0cc581c97137cd2bae1bc7b8619c
```bash
cd frontend
npm install
npm run dev
```

<<<<<<< HEAD
## Notes
- SQLite is used to keep the project easy to run without external infrastructure. Each microservice has a separate database file; replace with PostgreSQL for a production deployment.
- JWT secret and service URLs are configurable through environment variables.
- The dashboard measures real browser-observed request durations. Metrics reset when the page reloads.
- Failure simulation is a gateway-level switch and does not stop or delete a service/container.
=======
Open the URL printed by Vite (usually `http://localhost:5173`). Each frontend uses `/api` and Vite proxies it to the FastAPI backend at port 8000.

## NetPulse extras

From `03-netpulse/backend`, run `python -m pytest -q`, `python -m examples.async_probe_demo` and `python -m examples.sqlite_crud_demo`. NetPulse tests use isolated temporary SQLite databases. The live `netpulse.db` is local-only and ignored by Git.

NetPulse records one alert only when a device transitions from online to offline. Its probe endpoint is simulated and never contacts real network equipment.

## Notes

These are educational modular-monolith labs, not production monitoring or commerce platforms. The separate `NetPulse/` folder is retained as the Hands-on 2 in-memory backend baseline; the full-stack Hands-on 2–4 implementation is in `03-netpulse/`.
>>>>>>> 35059b4b685f0cc581c97137cd2bae1bc7b8619c
