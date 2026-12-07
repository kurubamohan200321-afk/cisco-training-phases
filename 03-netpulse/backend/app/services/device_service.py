from app.events import create_offline_alert
from app.models import DeviceCreate, DeviceResponse, StatusUpdate

class DeviceAlreadyExistsError(Exception): pass
class DeviceNotFoundError(Exception): pass

class DeviceService:
    def __init__(self, repository): self.repository=repository
    def register(self, data: DeviceCreate) -> DeviceResponse:
        if self.repository.get_device(data.device_id): raise DeviceAlreadyExistsError(data.device_id)
        return self.repository.add_device(DeviceResponse(**data.model_dump()))
    def list(self): return self.repository.list_devices()
    def get(self, device_id: str):
        device=self.repository.get_device(device_id)
        if not device: raise DeviceNotFoundError(device_id)
        return device
    def update_status(self, device_id: str, data: StatusUpdate):
        current=self.get(device_id)
        updated=self.repository.update_status(device_id, data.status)
        if current.status == "online" and data.status == "offline": create_offline_alert(self.repository, device_id)
        return updated
    def list_alerts(self): return self.repository.list_alerts()
