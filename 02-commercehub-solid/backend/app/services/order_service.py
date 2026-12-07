from app.contracts.order_repository import OrderRepository
from app.models import OrderRequest, OrderResponse

class OrderService:
    def __init__(self, repository: OrderRepository):
        self._repository = repository

    @staticmethod
    def calculate_total(items) -> float:
        return round(sum(item.quantity * item.unit_price for item in items), 2)

    def create_order(self, request: OrderRequest) -> OrderResponse:
        draft = OrderResponse(order_id=0, customer_name=request.customer_name,
                              items=request.items, total=self.calculate_total(request.items))
        return self._repository.save(draft)

    def list_orders(self) -> list[OrderResponse]:
        return self._repository.list_all()
