from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.models import (
    Alert,
    Device,
    DeviceCreate,
    DeviceStatusUpdate,
    DeviceSummary,
)
from app.repositories.in_memory import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

app = FastAPI(title="NetPulse API", version="1.0.0")
repository = InMemoryDeviceRepository()
device_service = DeviceService(repository)


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(_, exc: DeviceAlreadyExistsError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(_, exc: DeviceNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/devices", response_model=Device, status_code=201)
def register_device(device: DeviceCreate) -> Device:
    return device_service.register_device(device)


@app.get("/devices", response_model=list[Device])
def list_devices() -> list[Device]:
    return device_service.list_devices()


@app.get("/devices/summary", response_model=DeviceSummary)
def get_device_summary() -> DeviceSummary:
    return device_service.get_device_summary()


@app.get("/devices/{device_id}/probe")
async def probe_device(device_id: str) -> dict[str, str | bool]:
    device_service.get_device(device_id)
    return await simulate_device_probe(device_id)


@app.get("/devices/{device_id}", response_model=Device)
def get_device(device_id: str) -> Device:
    return device_service.get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=Device)
def update_device_status(device_id: str, update: DeviceStatusUpdate) -> Device:
    return device_service.update_device_status(device_id, update.status)


@app.get("/alerts", response_model=list[Alert])
def list_alerts() -> list[Alert]:
    return device_service.list_alerts()
