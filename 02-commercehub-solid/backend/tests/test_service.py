from app.models import OrderRequest
from app.repositories.in_memory_order_repository import InMemoryOrderRepository
from app.services.order_service import OrderService

def test_calculate_total():
    req=OrderRequest(customer_name="Anu",items=[{"name":"Notebook","quantity":2,"unit_price":50},{"name":"Pen","quantity":1,"unit_price":20}])
    assert OrderService.calculate_total(req.items)==120.0

def test_repository_contract_flow():
    service=OrderService(InMemoryOrderRepository())
    req=OrderRequest(customer_name="Anu",items=[{"name":"Pen","quantity":1,"unit_price":20}])
    assert service.create_order(req).order_id==1
    assert len(service.list_orders())==1
