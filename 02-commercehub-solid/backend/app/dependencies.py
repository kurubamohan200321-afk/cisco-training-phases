from functools import lru_cache
from app.repositories.in_memory_order_repository import InMemoryOrderRepository
from app.services.order_service import OrderService

@lru_cache(maxsize=1)
def get_repository() -> InMemoryOrderRepository:
    return InMemoryOrderRepository()

def get_order_service() -> OrderService:
    return OrderService(get_repository())
