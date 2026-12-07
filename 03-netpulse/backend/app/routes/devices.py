import structlog
from fastapi import APIRouter, Depends

from app.dependencies import get_service
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary, ProbeResponse, StatusUpdate
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

router = APIRouter()
logger = structlog.get_logger("netpulse")


@router.post("/devices", response_model=DeviceResponse, status_code=201)
def register_device(data: DeviceCreate, service: DeviceService = Depends(get_service, scope="function")) -> DeviceResponse:
    logger.info("device_registration_requested", device_id=data.device_id)
    return service.register(data)


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: DeviceService = Depends(get_service, scope="function")) -> list[DeviceResponse]:
    return service.list()


@router.get("/devices/summary", response_model=DeviceSummary)
def device_summary(service: DeviceService = Depends(get_service, scope="function")) -> DeviceSummary:
    return service.summary()


@router.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str, service: DeviceService = Depends(get_service, scope="function")) -> ProbeResponse:
    service.get(device_id)
    return ProbeResponse(**(await simulate_device_probe(device_id)))


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, service: DeviceService = Depends(get_service, scope="function")) -> DeviceResponse:
    return service.get(device_id)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_status(device_id: str, data: StatusUpdate, service: DeviceService = Depends(get_service, scope="function")) -> DeviceResponse:
    return service.update_status(device_id, data.status)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: DeviceService = Depends(get_service, scope="function")) -> list[AlertResponse]:
    return service.list_alerts()
