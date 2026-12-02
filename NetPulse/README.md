# NetPulse

NetPulse is a small FastAPI device-monitoring API using an in-memory repository.
It demonstrates a typed repository protocol, domain exceptions, collection-based
device summaries, and an asynchronous simulated probe.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the Swagger UI.

## Endpoints

- `POST /devices` — register a device
- `GET /devices` — list devices
- `GET /devices/{device_id}` — retrieve one device
- `PATCH /devices/{device_id}/status` — update status and record an alert on an online-to-offline transition
- `GET /alerts` — list alerts
- `GET /health` — health check
- `GET /devices/summary` — counts and sorted unique device types
- `GET /devices/{device_id}/probe` — deterministic simulated asynchronous probe

The probe does not contact a real device or change its status or alerts. All device
and alert data is held in memory and resets whenever the application process
restarts. No database or persistence layer is used.

## Tests and async demo

Run the focused test suite:

```bash
python -m pytest -q
```

Compare sequential and concurrent simulated probe waits:

```bash
python -m examples.async_probe_demo
```
