from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis
from uuid import UUID

from app.api import deps
from app.models.user import User
from app.schemas.order import OrderResponse, PaginatedOrderResponse
from app.services.order_service import order_service
from pydantic import BaseModel

router = APIRouter()

class CreateOrderRequest(BaseModel):
    shipping_address: str

@router.post("/", response_model=OrderResponse)
async def create_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    redis: Redis = Depends(deps.get_redis),
    order_req: CreateOrderRequest,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Create an order from cart.
    """
    return await order_service.create_order_from_cart(
        db, redis, user_id=current_user.id, shipping_address=order_req.shipping_address
    )

@router.get("/", response_model=PaginatedOrderResponse)
async def read_orders(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Retrieve own orders.
    """
    orders, total = await order_service.get_user_orders(db, current_user.id, skip=skip, limit=limit)
    return {
        "items": orders,
        "total": total,
        "page": skip // limit + 1,
        "size": limit
    }

@router.get("/{id}", response_model=OrderResponse)
async def read_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get a specific order by ID.
    """
    return await order_service.get_order(db, id, user_id=current_user.id)
