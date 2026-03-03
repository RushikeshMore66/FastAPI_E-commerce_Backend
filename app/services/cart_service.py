import json
from typing import Dict, Optional
from redis.asyncio import Redis
from fastapi import HTTPException
from app.schemas.cart import Cart, CartItem
from uuid import UUID

class CartService:
    def _get_cart_key(self, user_id: UUID) -> str:
        return f"cart:{user_id}"

    async def get_cart(self, redis: Redis, user_id: UUID) -> Cart:
        key = self._get_cart_key(user_id)
        data = await redis.get(key)
        if data:
            return Cart(**json.loads(data))
        return Cart(items={})

    async def add_item(self, redis: Redis, user_id: UUID, item: CartItem) -> Cart:
        cart = await self.get_cart(redis, user_id)
        
        # If item exists, update quantity, else add
        if item.product_id in cart.items:
            cart.items[item.product_id].quantity += item.quantity
        else:
            cart.items[item.product_id] = item
            
        await self._save_cart(redis, user_id, cart)
        return cart

    async def remove_item(self, redis: Redis, user_id: UUID, product_id: str) -> Cart:
        cart = await self.get_cart(redis, user_id)
        if product_id in cart.items:
            del cart.items[product_id]
            await self._save_cart(redis, user_id, cart)
        return cart

    async def clear_cart(self, redis: Redis, user_id: UUID) -> None:
        key = self._get_cart_key(user_id)
        await redis.delete(key)

    async def _save_cart(self, redis: Redis, user_id: UUID, cart: Cart) -> None:
        key = self._get_cart_key(user_id)
        # expire in 7 days
        await redis.setex(key, 604800, json.dumps(cart.model_dump()))

cart_service = CartService()
