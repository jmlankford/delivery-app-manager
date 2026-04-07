"""Order persistence service."""
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order
from app.utils.normalizer import NormalizedOrder


async def create_or_update_order(normalized: NormalizedOrder, db: AsyncSession) -> Order:
    """Upsert an order by (platform, platform_order_id). Idempotent."""
    result = await db.execute(
        select(Order).where(
            Order.platform == normalized.platform,
            Order.platform_order_id == normalized.platform_order_id,
        )
    )
    order = result.scalar_one_or_none()

    if order is None:
        order = Order(
            platform=normalized.platform,
            platform_order_id=normalized.platform_order_id,
            status=normalized.status,
            customer_name=normalized.customer_name,
            items_snapshot=normalized.items,
            subtotal_cents=normalized.subtotal_cents,
            total_cents=normalized.total_cents,
            error_reason=normalized.error_reason,
            raw_payload=normalized.raw_payload,
        )
        db.add(order)
    else:
        order.status = normalized.status
        order.customer_name = normalized.customer_name
        order.items_snapshot = normalized.items
        order.subtotal_cents = normalized.subtotal_cents
        order.total_cents = normalized.total_cents
        order.error_reason = normalized.error_reason
        order.raw_payload = normalized.raw_payload
        order.updated_at = datetime.now(timezone.utc)

    await db.flush()
    return order
