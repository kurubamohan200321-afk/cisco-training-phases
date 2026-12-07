from datetime import datetime, timezone

import structlog

from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary
from app.repositories.contracts import DeviceRepository

logger = structlog.get_logger("netpulse")


class DeviceAlreadyExistsError(Exception):
    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        super().__init__(f"Device '{device_id}' already exists")


class DeviceNotFoundError(Exception):
    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        super().__init__(f"Device '{device_id}' was not found")


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register(self, data: DeviceCreate) -> DeviceResponse:
        if self.repository.get_device(data.device_id):
            raise DeviceAlreadyExistsError(data.device_id)
        device = self.repository.add_device(DeviceResponse(**data.model_dump()))
        logger.info("device_registered", device_id=device.device_id)
        return device

    def list(self) -> list[DeviceResponse]:
        return self.repository.list_devices()

    def get(self, device_id: str) -> DeviceResponse:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        current = self.get(device_id)
        updated = self.repository.update_status(device_id, status)
        if current.status != updated.status:
            logger.info("device_status_changed", device_id=device_id,
                        previous_status=current.status, new_status=updated.status)
        if current.status == "online" and updated.status == "offline":
            alert = AlertResponse(
                device_id=device_id,
                message=f"Device '{device_id}' changed from online to offline.",
                timestamp=datetime.now(timezone.utc).isoformat(),
            )
            self.repository.save_alert(alert)
            logger.info("offline_alert_created", device_id=device_id)
        return updated

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()

    def summary(self) -> DeviceSummary:
        devices = self.repository.list_devices()
        return DeviceSummary(
            total_devices=len(devices),
            online_count=sum(device.status == "online" for device in devices),
            offline_count=sum(device.status == "offline" for device in devices),
            device_types=sorted({device.device_type for device in devices}),
        )
