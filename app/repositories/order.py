from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from app.repositories.base import BaseRepository
from app.models.order import Order
from app.schemas.order import OrderCreate, OrderUpdate
from uuid import UUID

class OrderRepository(BaseRepository[Order, OrderCreate, OrderUpdate]):
    async def get_by_user(
        self, db: AsyncSession, *, user_id: UUID, skip: int = 0, limit: int = 100
    ) -> tuple[List[Order], int]:
        query = select(Order).filter(Order.user_id == user_id, Order.is_deleted == False)

        total_result = await db.execute(select(func.count()).select_from(query.subquery()))
        total = total_result.scalar_one()

        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def get_multi_paginated(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> tuple[List[Order], int]:
        query = select(Order).filter(Order.is_deleted == False)

        total_result = await db.execute(select(func.count()).select_from(query.subquery()))
        total = total_result.scalar_one()

        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        items = list(result.scalars().all())

        return items, total

order_repo = OrderRepository(Order)
