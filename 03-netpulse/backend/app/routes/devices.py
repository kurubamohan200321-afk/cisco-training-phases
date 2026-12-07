from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_service
from app.models import DeviceCreate, DeviceResponse, StatusUpdate, AlertResponse
from app.services.device_service import DeviceService, DeviceAlreadyExistsError, DeviceNotFoundError
router=APIRouter()

@router.post("/devices", response_model=DeviceResponse, status_code=201)
def register_device(data: DeviceCreate, service: DeviceService=Depends(get_service)):
    try: return service.register(data)
    except DeviceAlreadyExistsError: raise HTTPException(status_code=409, detail="Device ID already exists")

@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: DeviceService=Depends(get_service)): return service.list()

@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, service: DeviceService=Depends(get_service)):
    try: return service.get(device_id)
    except DeviceNotFoundError: raise HTTPException(status_code=404, detail="Device not found")

@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_status(device_id: str, data: StatusUpdate, service: DeviceService=Depends(get_service)):
    try: return service.update_status(device_id, data)
    except DeviceNotFoundError: raise HTTPException(status_code=404, detail="Device not found")

@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: DeviceService=Depends(get_service)): return service.list_alerts()
