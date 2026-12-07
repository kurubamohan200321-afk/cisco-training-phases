from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str
    password: str = Field(min_length=8, max_length=100)

class LoginIn(BaseModel):
    email: str
    password: str

class ProductIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""
    price: float = Field(gt=0)
    stock: int = Field(ge=0)

class OrderIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=100)
