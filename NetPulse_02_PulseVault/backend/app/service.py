from datetime import datetime, timezone
from .errors import DeviceAlreadyExistsError, DeviceNotFoundError

class DeviceService:
    def __init__(self, repository): self.repository = repository
    def register_device(self, payload):
        if self.repository.get_device(payload.device_id): raise DeviceAlreadyExistsError(payload.device_id)
        return self.repository.add_device(payload.model_dump(mode="json"))
    def list_devices(self): return self.repository.list_devices()
    def get_device(self, device_id):
        device=self.repository.get_device(device_id)
        if not device: raise DeviceNotFoundError(device_id)
        return device
    def update_status(self, device_id, status):
        device=self.get_device(device_id)
        if device["status"] == "online" and status == "offline":
            self.repository.add_alert(device_id, f"Device {device_id} changed from online to offline")
        return self.repository.update_status(device_id,status)
    def list_alerts(self): return self.repository.list_alerts()
    def summary(self):
        devices=self.repository.list_devices()
        return {"total_devices":len(devices),"online_count":sum(d["status"]=="online" for d in devices),"offline_count":sum(d["status"]=="offline" for d in devices),"device_types":sorted({d["device_type"] for d in devices})}
