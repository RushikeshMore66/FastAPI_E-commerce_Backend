from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.repositories.base import BaseRepository
from app.models.product import Category
from app.schemas.product import CategoryCreate, CategoryBase

class CategoryUpdate(CategoryBase):
    pass

class CategoryRepository(BaseRepository[Category, CategoryCreate, CategoryUpdate]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[Category]:
        result = await db.execute(select(Category).filter(Category.name == name, Category.is_deleted == False))
        return result.scalars().first()

category_repo = CategoryRepository(Category)
