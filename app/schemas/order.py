from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from app.models.order import OrderStatus

class OrderItemBase(BaseModel):
    product_id: UUID
    quantity: int = Field(..., gt=0)

class OrderItemCreate(OrderItemBase):
    price_at_purchase: float = Field(..., gt=0)

class OrderItemResponse(OrderItemBase):
    id: UUID
    price_at_purchase: float

    model_config = ConfigDict(from_attributes=True)


class OrderBase(BaseModel):
    shipping_address: Optional[str] = None

class OrderCreate(OrderBase):
    total_amount: float
    items: List[OrderItemCreate]

class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    shipping_address: Optional[str] = None

class OrderResponse(OrderBase):
    id: UUID
    user_id: UUID
    status: OrderStatus
    total_amount: float
    items: List[OrderItemResponse] = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PaginatedOrderResponse(BaseModel):
    items: List[OrderResponse]
    total: int
    page: int
    size: int
