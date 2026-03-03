from typing import Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from app.repositories.base import BaseRepository
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate

class ProductRepository(BaseRepository[Product, ProductCreate, ProductUpdate]):
    async def get_multi_paginated(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100, search: Optional[str] = None
    ) -> tuple[List[Product], int]:
        query = select(Product).filter(Product.is_deleted == False)

        if search:
            query = query.filter(Product.name.ilike(f"%{search}%"))

        total_result = await db.execute(select(func.count()).select_from(query.subquery()))
        total = total_result.scalar_one()

        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        items = list(result.scalars().all())

        return items, total

product_repo = ProductRepository(Product)
