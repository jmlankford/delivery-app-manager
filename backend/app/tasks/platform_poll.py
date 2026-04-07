"""
Celery task: fallback order polling.

Runs every 2 minutes per platform to catch orders missed by webhooks.
Phase 3 replaces the stubs with real API client calls.
"""
import asyncio
import logging

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def poll_platform(platform: str) -> None:
    asyncio.run(_async_poll(platform))


async def _async_poll(platform: str) -> None:
    logger.info("Polling %s for recent orders (stub — Phase 3)", platform)
    # Phase 3: call platform API, normalize orders, upsert via order_service
