"""Celery application and Beat schedule."""
from celery import Celery
from celery.schedules import crontab

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "delivery_app",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.tasks.eighty_six_restore",
        "app.tasks.platform_poll",
        "app.tasks.platform_health",
        "app.tasks.alert_dispatch",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        # Check and restore 86'd items every minute
        "eighty-six-restore": {
            "task": "app.tasks.eighty_six_restore.check_and_restore",
            "schedule": crontab(minute="*"),
        },
        # Fallback order polling — every 2 minutes per platform
        "platform-poll-doordash": {
            "task": "app.tasks.platform_poll.poll_platform",
            "schedule": crontab(minute="*/2"),
            "args": ["doordash"],
        },
        "platform-poll-grubhub": {
            "task": "app.tasks.platform_poll.poll_platform",
            "schedule": crontab(minute="*/2"),
            "args": ["grubhub"],
        },
        "platform-poll-ubereats": {
            "task": "app.tasks.platform_poll.poll_platform",
            "schedule": crontab(minute="*/2"),
            "args": ["ubereats"],
        },
        # Platform health checks — every 5 minutes
        "platform-health-check": {
            "task": "app.tasks.platform_health.check_all_platforms",
            "schedule": crontab(minute="*/5"),
        },
    },
)
