"""
Order API endpoints.
Phase 1: list orders + today's summary.
"""
from datetime import datetime, date, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.order import Order

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("")
async def list_orders(
    platform: str | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    stmt = select(Order).order_by(Order.received_at.desc()).limit(limit).offset(offset)
    if platform:
        stmt = stmt.where(Order.platform == platform)
    result = await db.execute(stmt)
    orders = result.scalars().all()
    return {
        "items": [_serialize_order(o) for o in orders],
        "limit": limit,
        "offset": offset,
    }


@router.get("/today-summary")
async def today_summary(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    today_start = datetime.combine(date.today(), datetime.min.time()).replace(tzinfo=timezone.utc)
    stmt = (
        select(
            Order.platform,
            func.count(Order.id).label("count"),
            func.coalesce(func.sum(Order.total_cents), 0).label("total_cents"),
        )
        .where(and_(Order.received_at >= today_start, Order.status != "cancelled"))
        .group_by(Order.platform)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return {
        p: {"count": 0, "total_cents": 0}
        for p in ("square", "doordash", "grubhub", "ubereats")
    } | {row.platform: {"count": row.count, "total_cents": row.total_cents} for row in rows}


def _serialize_order(order: Order) -> dict[str, Any]:
    return {
        "id": str(order.id),
        "platform": order.platform,
        "platform_order_id": order.platform_order_id,
        "status": order.status,
        "customer_name": order.customer_name,
        "items_snapshot": order.items_snapshot,
        "subtotal_cents": order.subtotal_cents,
        "total_cents": order.total_cents,
        "error_reason": order.error_reason,
        "received_at": order.received_at.isoformat(),
        "updated_at": order.updated_at.isoformat(),
    }
