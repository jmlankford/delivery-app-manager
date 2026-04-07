"""Uber Eats webhook handler — Phase 3."""
import logging
from fastapi import APIRouter, Request, Response

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks/ubereats", tags=["webhooks"])


@router.post("")
async def ubereats_webhook(request: Request) -> Response:
    """Phase 3: HMAC validation + order normalization."""
    body = await request.body()
    logger.info("Uber Eats webhook received (%d bytes) — full handling in Phase 3", len(body))
    return Response(status_code=200)
