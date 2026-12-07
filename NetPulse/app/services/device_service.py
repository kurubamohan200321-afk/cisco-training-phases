from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.models import (
    Alert,
    Device,
    DeviceCreate,
    DeviceStatus,
    DeviceSummary,
)
from app.repositories.contracts import DeviceRepository


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register_device(self, device_data: DeviceCreate) -> Device:
        if self.repository.get_device(device_data.device_id) is not None:
            raise DeviceAlreadyExistsError(device_data.device_id)

        device = Device(**device_data.model_dump())
        return self.repository.add_device(device)

    def get_device(self, device_id: str) -> Device:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def list_devices(self) -> list[Device]:
        return self.repository.list_devices()

    def update_device_status(self, device_id: str, status: DeviceStatus) -> Device:
        current_device = self.get_device(device_id)
        if current_device.status == DeviceStatus.ONLINE and status == DeviceStatus.OFFLINE:
            self.repository.add_alert(
                Alert(
                    device_id=device_id,
                    message=f"Device '{device_id}' changed from online to offline.",
                )
            )

        updated_device = current_device.model_copy(update={"status": status})
        return self.repository.update_device(updated_device)

    def list_alerts(self) -> list[Alert]:
        return self.repository.list_alerts()

    def get_device_summary(self) -> DeviceSummary:
        devices = self.repository.list_devices()
        counts = {DeviceStatus.ONLINE: 0, DeviceStatus.OFFLINE: 0}
        device_types: set[str] = set()

        for device in devices:
            counts[device.status] += 1
            device_types.add(device.device_type)

        return DeviceSummary(
            total_devices=len(devices),
            online_count=counts[DeviceStatus.ONLINE],
            offline_count=counts[DeviceStatus.OFFLINE],
            device_types=sorted(device_types),
        )
