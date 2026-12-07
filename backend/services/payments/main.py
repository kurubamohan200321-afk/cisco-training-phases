from fastapi import FastAPI
from pydantic import BaseModel, Field
import uuid
app=FastAPI(title="Payment Service",version="1.0.0")
class PaymentIn(BaseModel):
    amount: float=Field(gt=0)
    order_reference: str
@app.get("/health")
def health(): return {"service":"payments","status":"healthy"}
@app.post("/api/payments")
def pay(data:PaymentIn):
    # Demonstration only: no real money or card details are processed.
    return {"payment_id":str(uuid.uuid4()),"order_reference":data.order_reference,
            "amount":data.amount,"status":"simulated_success"}
