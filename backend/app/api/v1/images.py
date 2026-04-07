"""Image upload API — stub for Phase 5."""
from typing import Any
from fastapi import APIRouter

router = APIRouter(prefix="/images", tags=["images"])


@router.post("/upload")
async def upload_image() -> dict[str, Any]:
    """Phase 5: handle multipart image upload, resize via Pillow, save to media volume."""
    return {"url": None, "message": "Image upload not yet implemented (Phase 5)"}
