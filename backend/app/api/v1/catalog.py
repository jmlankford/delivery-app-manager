"""Catalog (item management) API — stub for Phase 5."""
from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.catalog import CatalogItem

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/items")
async def list_items(db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    result = await db.execute(
        select(CatalogItem).where(CatalogItem.is_deleted == False).order_by(CatalogItem.name)
    )
    items = result.scalars().all()
    return {"items": [_serialize(i) for i in items]}


def _serialize(item: CatalogItem) -> dict[str, Any]:
    return {
        "id": str(item.id),
        "square_item_id": item.square_item_id,
        "name": item.name,
        "description": item.description,
        "category": item.category,
        "available_for_delivery": item.available_for_delivery,
        "image_url": item.image_url,
        "synced_at": item.synced_at.isoformat(),
    }
