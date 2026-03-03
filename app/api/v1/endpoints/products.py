from typing import Any, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.api import deps
from app.schemas.product import ProductResponse, ProductCreate, ProductUpdate, PaginatedProductResponse
from app.services.product_service import product_service

router = APIRouter()

@router.get("/", response_model=PaginatedProductResponse)
async def read_products(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None
) -> Any:
    """
    Retrieve products.
    """
    products, total = await product_service.get_products(db, skip=skip, limit=limit, search=search)
    return {
        "items": products,
        "total": total,
        "page": skip // limit + 1,
        "size": limit
    }

@router.post("/", response_model=ProductResponse)
async def create_product(
    *,
    db: AsyncSession = Depends(deps.get_db),
    product_in: ProductCreate,
    current_user = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    Create new product (Admin only).
    """
    return await product_service.create_product(db, obj_in=product_in)

@router.get("/{id}", response_model=ProductResponse)
async def read_product(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
) -> Any:
    """
    Get product by ID.
    """
    return await product_service.get_product(db, id=id)

@router.put("/{id}", response_model=ProductResponse)
async def update_product(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    product_in: ProductUpdate,
    current_user = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    Update a product (Admin only).
    """
    return await product_service.update_product(db, id=id, obj_in=product_in)

@router.delete("/{id}", response_model=ProductResponse)
async def delete_product(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: UUID,
    current_user = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    Delete a product (Admin only).
    """
    return await product_service.delete_product(db, id=id)
