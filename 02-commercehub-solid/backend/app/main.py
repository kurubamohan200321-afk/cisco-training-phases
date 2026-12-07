from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.dependencies import get_order_service
from app.models import OrderRequest, OrderResponse
from app.services.order_service import OrderService

app = FastAPI(title="CommerceHub API — SOLID", version="2.0.0", description="SRP, repository contract and dependency inversion")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health(): return {"status":"ok"}

@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(request: OrderRequest, service: OrderService = Depends(get_order_service)):
    return service.create_order(request)

@app.get("/orders", response_model=list[OrderResponse])
def list_orders(service: OrderService = Depends(get_order_service)):
    return service.list_orders()
