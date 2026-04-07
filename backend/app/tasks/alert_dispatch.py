"""
Celery task: send alert email asynchronously.

Runs in a worker process so email sending never blocks a webhook response.
Includes a 10-minute suppression window to prevent email storms during outages.
"""
import asyncio
import logging

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def dispatch_alert_email(self, alert_id: str) -> None:
    asyncio.run(_async_dispatch(alert_id))


async def _async_dispatch(alert_id: str) -> None:
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
    from sqlalchemy import select
    from app.config import get_settings
    from app.models.alert import Alert
    from app.utils.email import send_alert_email

    settings = get_settings()
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as db:
        result = await db.execute(select(Alert).where(Alert.id == alert_id))
        alert = result.scalar_one_or_none()
        if not alert or alert.email_sent:
            return

        # Check suppression window
        from app.services.alert_service import is_suppressed
        if await is_suppressed(alert.category, alert.platform, db):
            logger.info("Alert %s suppressed (same category+platform emailed recently)", alert_id)
            return

        subject = f"[{alert.level.upper()}] {alert.title}"
        body_text = (
            f"Platform: {alert.platform or 'N/A'}\n"
            f"Category: {alert.category}\n"
            f"Details: {alert.body or 'No details'}\n"
            f"Time: {alert.created_at.isoformat()}\n\n"
            f"Log in to your dashboard to acknowledge this alert."
        )

        sent = await send_alert_email(subject, body_text)
        if sent:
            alert.email_sent = True
            await db.commit()

    await engine.dispose()
