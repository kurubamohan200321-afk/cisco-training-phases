from functools import lru_cache
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService
@lru_cache(maxsize=1)
def get_repository(): return InMemoryDeviceRepository()
def get_service(): return DeviceService(get_repository())
