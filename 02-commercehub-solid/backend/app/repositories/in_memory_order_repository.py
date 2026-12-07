from app.models import OrderResponse

class InMemoryOrderRepository:
    def __init__(self):
        self._orders: list[OrderResponse] = []
        self._next_id = 1
    def save(self, order: OrderResponse) -> OrderResponse:
        saved = order.model_copy(deep=True, update={"order_id": self._next_id})
        self._next_id += 1
        self._orders.append(saved)
        return saved.model_copy(deep=True)
    def list_all(self) -> list[OrderResponse]:
        return [order.model_copy(deep=True) for order in self._orders]
