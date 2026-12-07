from pydantic import BaseModel, Field, field_validator
from typing import Literal
import ipaddress

class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=100)
    device_type: Literal["router", "switch", "server"]
    ip_address: str
    status: Literal["online", "offline"] = "online"
    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, value: str) -> str:
        try: ipaddress.IPv4Address(value)
        except ipaddress.AddressValueError as exc: raise ValueError("A valid IPv4 address is required") from exc
        return value

class DeviceResponse(DeviceCreate): pass
class StatusUpdate(BaseModel):
    status: Literal["online", "offline"]
class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: str
