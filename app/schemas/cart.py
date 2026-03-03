from pydantic import BaseModel, Field
from typing import Dict
from uuid import UUID

class CartItem(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)

class Cart(BaseModel):
    items: Dict[str, CartItem] = {}
