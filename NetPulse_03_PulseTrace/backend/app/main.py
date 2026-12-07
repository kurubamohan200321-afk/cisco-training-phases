import re, time, uuid, logging
import structlog
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .db import Base,engine,get_session
from . import models
from .repository import SQLAlchemyDeviceRepository
from .service import DeviceService
from .errors import DeviceAlreadyExistsError,DeviceNotFoundError
from .schemas import DeviceCreate,DeviceResponse,StatusUpdate,AlertResponse,DeviceSummary
from .probe import simulate_device_probe
from .logging_config import configure_logging
configure_logging(); log=structlog.get_logger("netpulse")
Base.metadata.create_all(bind=engine)
app=FastAPI(title="NetPulse API",version="3.0.0",description="Network device monitoring capstone — structured tracing edition")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.middleware("http")
async def request_tracing(request:Request,call_next):
    structlog.contextvars.clear_contextvars()
    supplied=request.headers.get("X-Request-ID","")
    request_id=supplied if re.fullmatch(r"[A-Za-z0-9_-]{1,64}",supplied) else uuid.uuid4().hex
    structlog.contextvars.bind_contextvars(request_id=request_id)
    started=time.perf_counter(); status_code=500
    try:
        response=await call_next(request); status_code=response.status_code
        response.headers["X-Request-ID"]=request_id
        return response
    except Exception as exc:
        log.exception("request_failed",error_type=type(exc).__name__)
        raise
    finally:
        log.info("request_completed",method=request.method,path=request.url.path,status_code=status_code,duration_ms=round((time.perf_counter()-started)*1000,2))
        structlog.contextvars.clear_contextvars()
def get_service(session:Session=Depends(get_session,scope="function")): return DeviceService(SQLAlchemyDeviceRepository(session))
@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_handler(request,exc):
    log.warning("device_conflict",error_type="DeviceAlreadyExistsError",device_id=str(exc))
    return JSONResponse(status_code=409,content={"detail":f"Device {exc} already exists"})
@app.exception_handler(DeviceNotFoundError)
async def missing_handler(request,exc):
    log.warning("device_not_found",error_type="DeviceNotFoundError",device_id=str(exc))
    return JSONResponse(status_code=404,content={"detail":f"Device {exc} was not found"})
@app.get("/health")
def health(): return {"status":"ok","storage":"sqlite","logging":"json"}
@app.post("/devices",response_model=DeviceResponse,status_code=201)
def create_device(payload:DeviceCreate,service:DeviceService=Depends(get_service)):
    log.info("device_registration_requested",device_id=payload.device_id)
    result=service.register_device(payload); log.info("device_registered",device_id=result["device_id"]); return result
@app.get("/devices",response_model=list[DeviceResponse])
def list_devices(service:DeviceService=Depends(get_service)): return service.list_devices()
@app.get("/devices/summary",response_model=DeviceSummary)
def summary(service:DeviceService=Depends(get_service)): return service.summary()
@app.get("/devices/{device_id}",response_model=DeviceResponse)
def get_device(device_id:str,service:DeviceService=Depends(get_service)): return service.get_device(device_id)
@app.patch("/devices/{device_id}/status",response_model=DeviceResponse)
def update_status(device_id:str,payload:StatusUpdate,service:DeviceService=Depends(get_service)):
    before=service.get_device(device_id); result=service.update_status(device_id,payload.status)
    if before["status"]!=payload.status:
        log.info("device_status_changed",device_id=device_id,previous_status=before["status"],status=payload.status)
        if before["status"]=="online" and payload.status=="offline": log.info("offline_alert_created",device_id=device_id)
    return result
@app.get("/devices/{device_id}/probe")
async def probe(device_id:str,service:DeviceService=Depends(get_service)):
    service.get_device(device_id); return await simulate_device_probe(device_id)
@app.get("/alerts",response_model=list[AlertResponse])
def alerts(service:DeviceService=Depends(get_service)): return service.list_alerts()
