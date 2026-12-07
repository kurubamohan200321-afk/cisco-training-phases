# NetPulse — Network Monitoring Architecture
A React + FastAPI educational device inventory. Register routers, switches and servers, update status, and record exactly one alert when an existing device transitions from online to offline. It does not ping real devices; storage is in-memory and resets on restart.

Run backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
Run frontend: `cd frontend && npm install && npm run dev`
