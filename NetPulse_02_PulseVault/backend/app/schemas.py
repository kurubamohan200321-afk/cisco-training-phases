from pydantic import BaseModel, Field, IPvAnyAddress
from typing import Literal
from datetime import datetime

class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=2, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=100)
    device_type: str = Field(min_length=2, max_length=40)
    ip_address: IPvAnyAddress
    status: Literal["online", "offline"] = "online"

class DeviceResponse(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: Literal["online", "offline"]

class StatusUpdate(BaseModel):
    status: Literal["online", "offline"]

class AlertResponse(BaseModel):
    id: int
    device_id: str
    message: str
    timestamp: datetime

class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]
