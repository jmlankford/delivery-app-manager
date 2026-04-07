"""
Celery task: auto-restore 86'd items.

Runs every minute via Beat. Checks two modes:
  - 'datetime': restore if restore_at <= NOW()
  - 'next_open': restore if current time >= today's opening time from hours_config
"""
import asyncio
import logging
from datetime import datetime, timezone

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def check_and_restore() -> None:
    asyncio.run(_async_check_and_restore())


async def _async_check_and_restore() -> None:
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
    from sqlalchemy import select, and_
    from app.config import get_settings
    from app.models.eighty_six import EightySixSchedule
    from app.models.hours_config import HoursConfig

    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    now = datetime.now(timezone.utc)

    async with session_factory() as db:
        result = await db.execute(
            select(EightySixSchedule).where(EightySixSchedule.is_restored == False)
        )
        schedules = result.scalars().all()

        for schedule in schedules:
            should_restore = False

            if schedule.mode == "datetime" and schedule.restore_at:
                should_restore = now >= schedule.restore_at
            elif schedule.mode == "next_open":
                # Get today's opening time
                day_of_week = now.weekday()
                hours_result = await db.execute(
                    select(HoursConfig).where(HoursConfig.day_of_week == day_of_week)
                )
                hours = hours_result.scalar_one_or_none()
                if hours and not hours.is_closed and hours.open_time:
                    open_dt = now.replace(
                        hour=hours.open_time.hour,
                        minute=hours.open_time.minute,
                        second=0,
                        microsecond=0,
                    )
                    # Only restore after opening time today
                    should_restore = now >= open_dt and now.date() > schedule.created_at.date()

            if should_restore:
                await _restore_item(schedule, db)

        await db.commit()
    await engine.dispose()


async def _restore_item(schedule: "EightySixSchedule", db) -> None:
    from sqlalchemy import select
    from app.models.catalog import CatalogItem
    from app.ws.manager import manager

    result = await db.execute(select(CatalogItem).where(CatalogItem.id == schedule.item_id))
    item = result.scalar_one_or_none()
    if not item:
        return

    # Phase 5: call Square Inventory API to set back IN_STOCK
    # integrations.square.inventory.set_in_stock(item.square_item_id)
    logger.info("Auto-restoring item %s (square_id=%s)", item.name, item.square_item_id)

    item.available_for_delivery = True
    schedule.is_restored = True
    schedule.restored_at = datetime.now(timezone.utc)

    await db.flush()

    # Notify browser
    import asyncio as _asyncio
    _asyncio.create_task(
        manager.publish("item_restored", {
            "item_id": str(item.id),
            "square_item_id": item.square_item_id,
            "name": item.name,
        })
    )
