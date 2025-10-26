from pydantic import BaseModel
from typing import Optional, Dict, Any, List

class IngestRequest(BaseModel):
    title: str
    content: str
    meta_data: Optional[Dict[str, Any]] = None

class ChatRequest(BaseModel):
    user_id: Optional[int] = None
    message: str
    order_id: Optional[str] = None

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    category: str
    image_url: str
    stock_quantity: int

class ProductResponse(BaseModel):
    class Config:
        orm_mode = True
    product_id: int
    name: str
    description: str
    price: float
    category: str
    image_url: str
    stock_quantity: int

class CartItemRequest(BaseModel):
    product_id: int
    quantity: int

class CartItemResponse(BaseModel):
    class Config:
        orm_mode = True
    cart_item_id: int
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    items: List[Dict[str, Any]]
    payment_method: str

class OrderResponse(BaseModel):
    class Config:
        orm_mode = True
    order_id: str
    status: str
    total_amount: float
    items: List[Dict[str, Any]]

class PaymentResponse(BaseModel):
    class Config:
        orm_mode = True
    payment_id: int
    order_id: str
    amount: float
    status: str
    payment_method: str

class TicketRequest(BaseModel):
    issue_description: str
