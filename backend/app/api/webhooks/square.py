"""
Square webhook handler.

Phase 1: signature validation + order ingestion.
Phase 3: catalog.version.updated triggers catalog sync.
"""
import hashlib
import hmac
import base64
import json
import logging
from typing import Any

from fastapi import APIRouter, Request, Response, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.dependencies import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks/square", tags=["webhooks"])


def _verify_signature(body: bytes, signature: str, url: str, signature_key: str) -> bool:
    """Square HMAC-SHA256 webhook signature verification."""
    combined = url + body.decode("utf-8")
    expected = base64.b64encode(
        hmac.new(signature_key.encode(), combined.encode(), hashlib.sha256).digest()
    ).decode()
    return hmac.compare_digest(expected, signature)


@router.post("")
async def square_webhook(request: Request, db: AsyncSession = Depends(get_db)) -> Response:
    settings = get_settings()
    body = await request.body()

    # Validate signature if key is configured
    if settings.square_webhook_signature_key:
        signature = request.headers.get("x-square-hmacsha256-signature", "")
        url = str(request.url)
        if not _verify_signature(body, signature, url, settings.square_webhook_signature_key):
            raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload: dict[str, Any] = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    event_type: str = payload.get("type", "")
    logger.info("Square webhook received: type=%s", event_type)

    if event_type.startswith("order."):
        await _handle_order_event(payload, db)
    elif event_type == "catalog.version.updated":
        # Phase 3: trigger catalog sync task
        logger.info("Square catalog version updated — sync will be wired in Phase 3")

    return Response(status_code=200)


async def _handle_order_event(payload: dict[str, Any], db: AsyncSession) -> None:
    """Phase 1: normalize and persist Square order events."""
    from app.utils.normalizer import normalize_square_order
    from app.services.order_service import create_or_update_order
    from app.ws.manager import manager

    order_data = payload.get("data", {}).get("object", {}).get("order", {})
    if not order_data:
        return

    normalized = normalize_square_order(order_data, raw_payload=payload)
    db_order = await create_or_update_order(normalized, db)

    await manager.publish("order", {
        "id": str(db_order.id),
        "platform": db_order.platform,
        "platform_order_id": db_order.platform_order_id,
        "status": db_order.status,
        "customer_name": db_order.customer_name,
        "total_cents": db_order.total_cents,
        "error_reason": db_order.error_reason,
        "received_at": db_order.received_at.isoformat(),
    })

    if db_order.status == "error":
        from app.services.alert_service import create_alert
        await create_alert(
            level="error",
            category="order_error",
            platform="square",
            order_id=db_order.id,
            title=f"Square order error: {db_order.platform_order_id}",
            body=db_order.error_reason,
            db=db,
        )
