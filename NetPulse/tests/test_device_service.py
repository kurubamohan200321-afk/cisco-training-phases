import pytest

from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.models import DeviceCreate, DeviceStatus
from app.repositories.in_memory import InMemoryDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def create_device(
    device_id: str,
    device_type: str,
    status: DeviceStatus = DeviceStatus.ONLINE,
) -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name=f"{device_id} device",
        device_type=device_type,
        ip_address="192.168.10.1",
        status=status,
    )


def test_empty_device_summary(service: DeviceService) -> None:
    assert service.get_device_summary().model_dump() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_populated_summary_counts_and_sorts_unique_types(service: DeviceService) -> None:
    service.register_device(create_device("RTR-101", "router"))
    service.register_device(create_device("SW-102", "switch"))
    service.register_device(create_device("RTR-103", "router"))
    service.update_device_status("RTR-101", DeviceStatus.OFFLINE)

    summary = service.get_device_summary()

    assert summary.model_dump() == {
        "total_devices": 3,
        "online_count": 2,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }


def test_duplicate_device_raises_domain_error(service: DeviceService) -> None:
    service.register_device(create_device("RTR-101", "router"))

    with pytest.raises(DeviceAlreadyExistsError, match="RTR-101"):
        service.register_device(create_device("RTR-101", "router"))


def test_missing_device_raises_domain_error(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError, match="MISSING"):
        service.get_device("MISSING")


def test_repeated_offline_status_creates_only_one_alert(service: DeviceService) -> None:
    service.register_device(create_device("RTR-101", "router"))

    service.update_device_status("RTR-101", DeviceStatus.OFFLINE)
    service.update_device_status("RTR-101", DeviceStatus.OFFLINE)

    assert len(service.list_alerts()) == 1
