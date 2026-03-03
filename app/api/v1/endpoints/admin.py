from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api import deps
from app.models.user import User
from app.models.order import Order, OrderStatus
from app.models.product import Product

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_stats(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_superuser)
) -> Any:
    """
    Get admin dashboard statistics.
    """
    # Total Users
    users_count = await db.scalar(select(func.count(User.id)))
    
    # Total Orders
    orders_count = await db.scalar(select(func.count(Order.id)))
    
    # Total Revenue (only paid orders)
    revenue_result = await db.scalar(
        select(func.sum(Order.total_amount)).where(Order.status == OrderStatus.PAID)
    )
    total_revenue = float(revenue_result) if revenue_result else 0.0

    # Low stock products (< 5)
    low_stock = await db.scalar(
        select(func.count(Product.id)).where(Product.stock < 5)
    )

    return {
        "total_users": users_count,
        "total_orders": orders_count,
        "total_revenue": total_revenue,
        "low_stock_products": low_stock
    }
