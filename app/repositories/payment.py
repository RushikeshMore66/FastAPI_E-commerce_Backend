from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.models.payment import Payment
from pydantic import BaseModel

class PaymentCreate(BaseModel):
    order_id: str
    stripe_charge_id: Optional[str] = None
    amount: float
    status: str
    payment_method: Optional[str] = None

class PaymentUpdate(BaseModel):
    stripe_charge_id: Optional[str] = None
    status: Optional[str] = None

class PaymentRepository(BaseRepository[Payment, PaymentCreate, PaymentUpdate]):
    async def get_by_order(self, db: AsyncSession, *, order_id: str) -> Optional[Payment]:
        result = await db.execute(select(Payment).filter(Payment.order_id == order_id, Payment.is_deleted == False))
        return result.scalars().first()

    async def get_by_stripe_charge_id(self, db: AsyncSession, *, stripe_charge_id: str) -> Optional[Payment]:
        result = await db.execute(select(Payment).filter(Payment.stripe_charge_id == stripe_charge_id, Payment.is_deleted == False))
        return result.scalars().first()

payment_repo = PaymentRepository(Payment)
