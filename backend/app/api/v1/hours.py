"""Hours management API — stub for Phase 4."""
from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.hours_config import HoursConfig, MasterToggle

router = APIRouter(prefix="/hours", tags=["hours"])

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@router.get("")
async def get_hours(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    result = await db.execute(select(HoursConfig).order_by(HoursConfig.day_of_week))
    configs = result.scalars().all()
    toggle_result = await db.execute(select(MasterToggle))
    toggle = toggle_result.scalar_one_or_none()
    return {
        "days": [
            {
                "day_of_week": c.day_of_week,
                "day_name": DAY_NAMES[c.day_of_week],
                "open_time": c.open_time.strftime("%H:%M") if c.open_time else None,
                "close_time": c.close_time.strftime("%H:%M") if c.close_time else None,
                "is_closed": c.is_closed,
            }
            for c in configs
        ],
        "master_toggle": {
            "all_platforms_open": toggle.all_platforms_open if toggle else True,
            "changed_at": toggle.changed_at.isoformat() if toggle else None,
        },
    }


@router.post("/master-toggle")
async def master_toggle(
    body: dict[str, Any],
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Phase 4 will wire this to all platform clients. Stub saves state only."""
    from datetime import datetime, timezone
    open_state: bool = body.get("open", True)
    result = await db.execute(select(MasterToggle))
    toggle = result.scalar_one_or_none()
    if toggle is None:
        toggle = MasterToggle(id=True, all_platforms_open=open_state)
        db.add(toggle)
    else:
        toggle.all_platforms_open = open_state
        toggle.changed_at = datetime.now(timezone.utc)
        toggle.changed_reason = body.get("reason")
    await db.flush()
    return {"all_platforms_open": toggle.all_platforms_open}
