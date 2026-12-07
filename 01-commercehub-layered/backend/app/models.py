from pydantic import BaseModel, Field, ConfigDict
from typing import List

class OrderItem(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)

class OrderRequest(BaseModel):
    customer_name: str = Field(min_length=1, max_length=120)
    items: List[OrderItem] = Field(min_length=1)

class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    order_id: int
    customer_name: str
    items: List[OrderItem]
    total: float
