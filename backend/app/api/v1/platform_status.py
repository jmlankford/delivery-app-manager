"""Platform status API."""
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.platform_status import PlatformStatus

router = APIRouter(prefix="/platform-status", tags=["platform-status"])

PLATFORMS = ("square", "doordash", "grubhub", "ubereats")


@router.get("")
async def get_platform_status(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    result = await db.execute(select(PlatformStatus))
    rows = {r.platform: r for r in result.scalars().all()}
    return {
        p: _serialize(rows[p]) if p in rows else _default(p)
        for p in PLATFORMS
    }


def _serialize(ps: PlatformStatus) -> dict[str, Any]:
    return {
        "platform": ps.platform,
        "is_online": ps.is_online,
        "accepting_orders": ps.accepting_orders,
        "last_checked_at": ps.last_checked_at.isoformat(),
        "last_error": ps.last_error,
    }


def _default(platform: str) -> dict[str, Any]:
    return {
        "platform": platform,
        "is_online": None,
        "accepting_orders": None,
        "last_checked_at": None,
        "last_error": "Not yet checked",
    }
