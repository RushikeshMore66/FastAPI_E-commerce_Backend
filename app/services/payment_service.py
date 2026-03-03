import stripe
from fastapi import Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.config import settings
from app.repositories.order import order_repo
from app.repositories.payment import payment_repo
from app.models.order import OrderStatus
from app.schemas.payment import PaymentCreate

stripe.api_key = settings.STRIPE_API_KEY

class PaymentService:
    async def create_checkout_session(self, db: AsyncSession, order_id: UUID) -> str:
        order = await order_repo.get(db, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        if order.status != OrderStatus.PENDING:
            raise HTTPException(status_code=400, detail="Order already processed")

        # Create Stripe Checkout Session
        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'unit_amount': int(order.total_amount * 100),  # Stripe requires cents
                        'product_data': {
                            'name': f'Order #{order.id}',
                        },
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=f"http://localhost:8000/api/v1/payments/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url="http://localhost:8000/api/v1/payments/cancel",
                client_reference_id=str(order.id)
            )
            return checkout_session.url
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    async def handle_stripe_webhook(self, db: AsyncSession, payload: bytes, sig_header: str) -> None:
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe.error.SignatureVerificationError as e:
            raise HTTPException(status_code=400, detail="Invalid signature")

        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            order_id = session.get('client_reference_id')
            
            if order_id:
                order = await order_repo.get(db, UUID(order_id))
                if order:
                    order.status = OrderStatus.PAID
                    db.add(order)
                    
                    # Create Payment Record
                    payment_in = PaymentCreate(
                        order_id=str(order.id),
                        stripe_charge_id=session.get('payment_intent'),
                        amount=float(session.get('amount_total', 0)) / 100,
                        status="COMPLETED"
                    )
                    await payment_repo.create(db, obj_in=payment_in)
                    await db.commit()

payment_service = PaymentService()
