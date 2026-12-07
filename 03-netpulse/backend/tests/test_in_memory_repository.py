import pytest

from app.models import DeviceCreate
from app.repositories.in_memory import InMemoryDeviceRepository
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError, DeviceService


def new_device(device_id="RTR-MEM-1", device_type="router", status="online"):
    return DeviceCreate(
        device_id=device_id, name="Test Device", device_type=device_type,
        ip_address="192.168.10.10", status=status,
    )


def test_memory_repository_summary_and_unique_sorted_types():
    service = DeviceService(InMemoryDeviceRepository())
    assert service.summary().total_devices == 0
    service.register(new_device(device_type="switch"))
    service.register(new_device("RTR-MEM-2", "router", "offline"))
    summary = service.summary()
    assert summary.total_devices == 2
    assert summary.online_count == 1
    assert summary.offline_count == 1
    assert summary.device_types == ["router", "switch"]


def test_memory_repository_domain_errors():
    service = DeviceService(InMemoryDeviceRepository())
    service.register(new_device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(new_device())
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
