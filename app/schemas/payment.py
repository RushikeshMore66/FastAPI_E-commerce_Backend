from pydantic import BaseModel
from typing import Optional

class PaymentCreate(BaseModel):
    order_id: str
    stripe_charge_id: Optional[str] = None
    amount: float
    status: str
    payment_method: Optional[str] = None

class PaymentUpdate(BaseModel):
    stripe_charge_id: Optional[str] = None
    status: Optional[str] = None
