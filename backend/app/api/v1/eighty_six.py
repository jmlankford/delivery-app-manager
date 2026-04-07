"""86 management API — stub for Phase 5."""
from typing import Any
from fastapi import APIRouter

router = APIRouter(prefix="/eighty-six", tags=["eighty-six"])


@router.get("")
async def list_active_eighty_six() -> dict[str, Any]:
    """Phase 5: return active 86 schedules."""
    return {"items": []}
