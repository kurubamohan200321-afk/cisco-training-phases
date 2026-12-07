import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService, DeviceAlreadyExistsError, DeviceNotFoundError


def device(status="online", device_id="RTR-101"):
    return DeviceCreate(
        device_id=device_id, name="Branch Router", device_type="router",
        ip_address="192.168.10.1", status=status,
    )


def test_register_and_duplicate():
    service = DeviceService(InMemoryDeviceRepository())
    service.register(device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device())


def test_online_to_offline_creates_one_alert_only():
    service = DeviceService(InMemoryDeviceRepository())
    service.register(device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    assert len(service.list_alerts()) == 1


def test_initial_offline_registration_does_not_alert():
    service = DeviceService(InMemoryDeviceRepository())
    service.register(device(status="offline"))
    assert service.list_alerts() == []


def test_missing_device():
    service = DeviceService(InMemoryDeviceRepository())
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
