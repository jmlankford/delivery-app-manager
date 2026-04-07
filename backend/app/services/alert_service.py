"""Alert creation and management."""
import uuid
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert


async def create_alert(
    level: str,
    category: str,
    title: str,
    db: AsyncSession,
    platform: str | None = None,
    order_id: uuid.UUID | None = None,
    body: str | None = None,
) -> Alert:
    alert = Alert(
        level=level,
        category=category,
        platform=platform,
        order_id=order_id,
        title=title,
        body=body,
    )
    db.add(alert)
    await db.flush()

    # Enqueue email dispatch as background task
    _enqueue_email(alert)
    return alert


def _enqueue_email(alert: Alert) -> None:
    """Enqueue Celery email dispatch task. Import inline to avoid circular deps."""
    try:
        from app.tasks.alert_dispatch import dispatch_alert_email
        dispatch_alert_email.delay(str(alert.id))
    except Exception:
        pass  # Celery not available during tests / Phase 0


async def is_suppressed(category: str, platform: str | None, db: AsyncSession) -> bool:
    """Return True if the same category+platform was emailed within the last 10 minutes."""
    ten_min_ago = datetime.now(timezone.utc) - timedelta(minutes=10)
    stmt = select(Alert).where(
        and_(
            Alert.category == category,
            Alert.platform == platform,
            Alert.email_sent == True,
            Alert.created_at >= ten_min_ago,
        )
    ).limit(1)
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None
