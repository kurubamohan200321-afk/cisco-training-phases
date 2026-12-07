from app.models import OrderRequest
from app.repository import OrderRepository
from app.service import OrderService

def test_calculate_total_is_120():
    service = OrderService(OrderRepository())
    request = OrderRequest(customer_name="Anu", items=[{"name":"Notebook","quantity":2,"unit_price":50},{"name":"Pen","quantity":1,"unit_price":20}])
    assert service.calculate_total(request.items) == 120.0

def test_create_and_list_order():
    service = OrderService(OrderRepository())
    request = OrderRequest(customer_name="Anu", items=[{"name":"Pen","quantity":1,"unit_price":20}])
    created = service.create_order(request)
    assert created.order_id == 1
    assert service.list_orders()[0].customer_name == "Anu"
