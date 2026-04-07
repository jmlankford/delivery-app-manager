"""
Celery task: platform health checks.

Runs every 5 minutes. Detects when a platform goes offline and creates alerts.
Phase 3 replaces stubs with real API calls.
"""
import asyncio
import logging
from datetime import datetime, timezone

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)

PLATFORMS = ("square", "doordash", "grubhub", "ubereats")


@celery_app.task
def check_all_platforms() -> None:
    asyncio.run(_async_check())


async def _async_check() -> None:
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
    from sqlalchemy import select
    from app.config import get_settings
    from app.models.platform_status import PlatformStatus

    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    now = datetime.now(timezone.utc)

    async with session_factory() as db:
        for platform in PLATFORMS:
            result = await db.execute(
                select(PlatformStatus).where(PlatformStatus.platform == platform)
            )
            status = result.scalar_one_or_none()
            if status is None:
                status = PlatformStatus(platform=platform)
                db.add(status)

            # Phase 3: replace with real API health check
            # is_healthy = await check_platform_api(platform)
            is_healthy = True  # stub — assume healthy until Phase 3

            if not is_healthy and status.is_online:
                status.is_online = False
                status.last_error = "Health check failed"
                logger.warning("Platform %s appears offline", platform)
                # Phase 3: create alert
            elif is_healthy and not status.is_online:
                status.is_online = True
                status.last_error = None
                logger.info("Platform %s back online", platform)

            status.last_checked_at = now

        await db.commit()
    await engine.dispose()
