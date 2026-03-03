from typing import Any
from fastapi import APIRouter, Depends
from redis.asyncio import Redis

from app.api import deps
from app.schemas.cart import Cart, CartItem
from app.services.cart_service import cart_service
from app.models.user import User

router = APIRouter()

@router.get("/", response_model=Cart)
async def get_cart(
    redis: Redis = Depends(deps.get_redis),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Get current user's cart.
    """
    return await cart_service.get_cart(redis, current_user.id)

@router.post("/items", response_model=Cart)
async def add_item_to_cart(
    *,
    redis: Redis = Depends(deps.get_redis),
    item_in: CartItem,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Add item to cart.
    """
    return await cart_service.add_item(redis, current_user.id, item_in)

@router.delete("/items/{product_id}", response_model=Cart)
async def remove_item_from_cart(
    *,
    redis: Redis = Depends(deps.get_redis),
    product_id: str,
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Remove item from cart.
    """
    return await cart_service.remove_item(redis, current_user.id, product_id)

@router.delete("/", response_model=dict)
async def clear_cart(
    redis: Redis = Depends(deps.get_redis),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    """
    Clear the entire cart.
    """
    await cart_service.clear_cart(redis, current_user.id)
    return {"message": "Cart cleared"}
