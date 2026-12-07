from fastapi import FastAPI, Depends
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

Base.metadata.create_all(bind=engine)
app=FastAPI(title="NetPulse API",version="2.0.0",description="Network device monitoring capstone — SQLite edition")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
def get_service(session:Session=Depends(get_session,scope="function")): return DeviceService(SQLAlchemyDeviceRepository(session))
@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_handler(request,exc): return JSONResponse(status_code=409,content={"detail":f"Device {exc} already exists"})
@app.exception_handler(DeviceNotFoundError)
async def missing_handler(request,exc): return JSONResponse(status_code=404,content={"detail":f"Device {exc} was not found"})
@app.get("/health")
def health(): return {"status":"ok","storage":"sqlite"}
@app.post("/devices",response_model=DeviceResponse,status_code=201)
def create_device(payload:DeviceCreate,service:DeviceService=Depends(get_service)): return service.register_device(payload)
@app.get("/devices",response_model=list[DeviceResponse])
def list_devices(service:DeviceService=Depends(get_service)): return service.list_devices()
@app.get("/devices/summary",response_model=DeviceSummary)
def summary(service:DeviceService=Depends(get_service)): return service.summary()
@app.get("/devices/{device_id}",response_model=DeviceResponse)
def get_device(device_id:str,service:DeviceService=Depends(get_service)): return service.get_device(device_id)
@app.patch("/devices/{device_id}/status",response_model=DeviceResponse)
def update_status(device_id:str,payload:StatusUpdate,service:DeviceService=Depends(get_service)): return service.update_status(device_id,payload.status)
@app.get("/devices/{device_id}/probe")
async def probe(device_id:str,service:DeviceService=Depends(get_service)):
    service.get_device(device_id); return await simulate_device_probe(device_id)
@app.get("/alerts",response_model=list[AlertResponse])
def alerts(service:DeviceService=Depends(get_service)): return service.list_alerts()
