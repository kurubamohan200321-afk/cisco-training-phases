from .models import OrderRequest, OrderResponse
from .repository import OrderRepository

class OrderService:
    def __init__(self, repository: OrderRepository):
        self.repository = repository

    @staticmethod
    def calculate_total(items) -> float:
        return round(sum(item.quantity * item.unit_price for item in items), 2)

    def create_order(self, request: OrderRequest) -> OrderResponse:
        draft = OrderResponse(order_id=0, customer_name=request.customer_name,
                              items=request.items, total=self.calculate_total(request.items))
        return self.repository.save(draft)

    def list_orders(self) -> list[OrderResponse]:
        return self.repository.list_all()
