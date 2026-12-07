from copy import deepcopy
from app.models import DeviceResponse, AlertResponse

class InMemoryDeviceRepository:
    def __init__(self):
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []
    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        self._devices[device.device_id] = device.model_copy(deep=True)
        return device.model_copy(deep=True)
    def list_devices(self) -> list[DeviceResponse]: return [d.model_copy(deep=True) for d in self._devices.values()]
    def get_device(self, device_id: str):
        device=self._devices.get(device_id)
        return device.model_copy(deep=True) if device else None
    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        device=self._devices[device_id].model_copy(deep=True, update={"status":status})
        self._devices[device_id]=device
        return device.model_copy(deep=True)
    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        self._alerts.append(alert.model_copy(deep=True)); return alert.model_copy(deep=True)
    def list_alerts(self) -> list[AlertResponse]: return [a.model_copy(deep=True) for a in self._alerts]
