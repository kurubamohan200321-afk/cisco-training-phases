from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .models import OrderRequest, OrderResponse
from .repository import OrderRepository
from .service import OrderService

app = FastAPI(title="CommerceHub API", version="1.0.0", description="Layered order management training API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
repository = OrderRepository()
service = OrderService(repository)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(request: OrderRequest):
    return service.create_order(request)

@app.get("/orders", response_model=list[OrderResponse])
def list_orders():
    return service.list_orders()
