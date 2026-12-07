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
```bash
cd frontend
npm install
npm run dev
```

## Notes
- SQLite is used to keep the project easy to run without external infrastructure. Each microservice has a separate database file; replace with PostgreSQL for a production deployment.
- JWT secret and service URLs are configurable through environment variables.
- The dashboard measures real browser-observed request durations. Metrics reset when the page reloads.
- Failure simulation is a gateway-level switch and does not stop or delete a service/container.
