from typing import List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from uuid import UUID

from app.repositories.order import order_repo
from app.repositories.product import product_repo
from app.services.cart_service import cart_service
from redis.asyncio import Redis
from app.models.order import Order, OrderItem, OrderStatus
from app.schemas.order import OrderCreate, OrderItemCreate
from app.core.celery_app import celery_app

class OrderService:
    async def create_order_from_cart(self, db: AsyncSession, redis: Redis, user_id: UUID, shipping_address: str) -> Order:
        cart = await cart_service.get_cart(redis, user_id)
        if not cart.items:
            raise HTTPException(status_code=400, detail="Cart is empty")

        total_amount = 0.0
        order_items = []

        # Validate stock and calculate total
        for product_id, item in cart.items.items():
            product = await product_repo.get(db, UUID(product_id))
            if not product:
                raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
            if product.stock < item.quantity:
                raise HTTPException(status_code=400, detail=f"Insufficient stock for {product.name}")
            
            # Decrease stock
            product.stock -= item.quantity
            db.add(product)

            # Calculate item total
            price_at_purchase = product.price
            total_amount += float(price_at_purchase) * item.quantity

            order_items.append(
                OrderItemCreate(
                    product_id=UUID(product_id),
                    quantity=item.quantity,
                    price_at_purchase=float(price_at_purchase)
                )
            )

        # Create Order
        order_in = OrderCreate(
            shipping_address=shipping_address,
            total_amount=total_amount,
            items=order_items
        )

        db_order = Order(
            user_id=user_id,
            shipping_address=order_in.shipping_address,
            total_amount=order_in.total_amount,
            status=OrderStatus.PENDING
        )
        db.add(db_order)
        await db.commit()
        await db.refresh(db_order)

        # Create Order Items
        for item_in in order_in.items:
            db_item = OrderItem(
                order_id=db_order.id,
                product_id=item_in.product_id,
                quantity=item_in.quantity,
                price_at_purchase=item_in.price_at_purchase
            )
            db.add(db_item)
        
        await db.commit()
        await db.refresh(db_order)

        # Clear Cart
        await cart_service.clear_cart(redis, user_id)

        # Send Confirmation Email via Celery
        celery_app.send_task("app.worker.send_order_confirmation_email", args=[str(user_id), str(db_order.id)])

        return db_order

    async def get_user_orders(self, db: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 100) -> Tuple[List[Order], int]:
        return await order_repo.get_by_user(db, user_id=user_id, skip=skip, limit=limit)
    
    async def get_order(self, db: AsyncSession, order_id: UUID, user_id: UUID = None) -> Order:
        order = await order_repo.get(db, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        if user_id and order.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to access this order")
        return order

order_service = OrderService()
