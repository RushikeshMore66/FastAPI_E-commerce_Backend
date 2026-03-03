from typing import Tuple, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from uuid import UUID

from app.repositories.product import product_repo
from app.repositories.category import category_repo
from app.models.product import Product, Category
from app.schemas.product import ProductCreate, ProductUpdate, CategoryCreate

class ProductService:
    async def get_products(
        self, db: AsyncSession, skip: int = 0, limit: int = 100, search: Optional[str] = None
    ) -> Tuple[List[Product], int]:
        return await product_repo.get_multi_paginated(db, skip=skip, limit=limit, search=search)

    async def get_product(self, db: AsyncSession, id: UUID) -> Product:
        product = await product_repo.get(db, id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product

    async def create_product(self, db: AsyncSession, obj_in: ProductCreate) -> Product:
        category = await category_repo.get(db, obj_in.category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        return await product_repo.create(db, obj_in=obj_in)

    async def update_product(self, db: AsyncSession, id: UUID, obj_in: ProductUpdate) -> Product:
        product = await product_repo.get(db, id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        if obj_in.category_id:
            category = await category_repo.get(db, obj_in.category_id)
            if not category:
                raise HTTPException(status_code=404, detail="Category not found")
        return await product_repo.update(db, db_obj=product, obj_in=obj_in)

    async def delete_product(self, db: AsyncSession, id: UUID) -> Product:
        product = await product_repo.get(db, id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return await product_repo.remove(db, id=id)

product_service = ProductService()
