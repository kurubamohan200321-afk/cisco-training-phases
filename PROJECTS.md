# Project map

| Folder | Purpose | Key API |
|---|---|---|
| `01-commercehub-layered` | Layered order management | `GET /health`, `POST /orders`, `GET /orders` |
| `02-commercehub-solid` | SOLID/refactored order management | `GET /health`, `POST /orders`, `GET /orders` |
| `03-netpulse` | React network-monitoring dashboard with FastAPI, SQLite persistence and request tracing | `POST /devices`, `GET /devices`, `GET /devices/summary`, `PATCH /devices/{device_id}/status`, `GET /devices/{device_id}/probe`, `GET /alerts`, `GET /health` |

All three projects are independent and include a React/Vite frontend, FastAPI backend, tests and README. NetPulse also retains the in-memory repository implementation for Hands-on 2 exercises while using SQLite in the running application.
