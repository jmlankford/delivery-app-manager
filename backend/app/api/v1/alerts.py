"""Alert API endpoints."""
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.alert import Alert

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("")
async def list_alerts(
    acknowledged: bool | None = None,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    stmt = select(Alert).order_by(Alert.created_at.desc()).limit(200)
    if acknowledged is not None:
        stmt = stmt.where(Alert.is_acknowledged == acknowledged)
    result = await db.execute(stmt)
    alerts = result.scalars().all()
    return {"items": [_serialize(a) for a in alerts]}


@router.patch("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: UUID, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_acknowledged = True
    alert.acknowledged_at = datetime.now(timezone.utc)
    await db.flush()
    return _serialize(alert)


def _serialize(alert: Alert) -> dict[str, Any]:
    return {
        "id": str(alert.id),
        "level": alert.level,
        "category": alert.category,
        "platform": alert.platform,
        "order_id": str(alert.order_id) if alert.order_id else None,
        "title": alert.title,
        "body": alert.body,
        "is_acknowledged": alert.is_acknowledged,
        "email_sent": alert.email_sent,
        "created_at": alert.created_at.isoformat(),
        "acknowledged_at": alert.acknowledged_at.isoformat() if alert.acknowledged_at else None,
    }
