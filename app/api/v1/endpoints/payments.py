from typing import Any
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.api import deps
from app.models.user import User
from app.services.payment_service import payment_service

router = APIRouter()

@router.post("/create-checkout-session/{order_id}")
async def create_checkout_session(
    order_id: UUID,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Create Stripe Checkout session for an order.
    """
    url = await payment_service.create_checkout_session(db, order_id=order_id)
    return {"url": url}

@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(deps.get_db)
) -> Any:
    """
    Stripe Webhook for receiving payment updates.
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    await payment_service.handle_stripe_webhook(db, payload, sig_header)
    return {"status": "success"}

@router.get("/success")
async def payment_success(session_id: str):
    return {"message": "Payment successful!", "session_id": session_id}

@router.get("/cancel")
async def payment_cancel():
    return {"message": "Payment cancelled. You can try again later."}
