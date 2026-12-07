# Project map

| Folder | Purpose | Key API |
|---|---|---|
| `01-commercehub-layered` | Layered order management | `GET /health`, `POST /orders`, `GET /orders` |
| `02-commercehub-solid` | SOLID/refactored order management | `GET /health`, `POST /orders`, `GET /orders` |
| `03-netpulse` | Network device inventory and offline alerts | `POST /devices`, `GET /devices`, `GET /devices/{device_id}`, `PATCH /devices/{device_id}/status`, `GET /alerts`, `GET /health` |

All three projects are independent and include their own React/Vite frontend, FastAPI backend, tests and README.
