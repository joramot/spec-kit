from celery import Celery
from celery.schedules import crontab

from src.core.config import settings

celery_app = Celery(
    "eam",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "src.tasks.maintenance_tasks",
        "src.tasks.alert_tasks",
        "src.tasks.email_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Celery Beat schedule
celery_app.conf.beat_schedule = {
    # Daily at 06:00 UTC: generate preventive work orders
    "generate-preventive-work-orders": {
        "task": "src.tasks.maintenance_tasks.check_and_generate_work_orders",
        "schedule": crontab(hour=6, minute=0),
    },
    # Daily at 06:30 UTC: detect and dispatch alerts
    "detect-and-dispatch-alerts": {
        "task": "src.tasks.alert_tasks.detect_and_dispatch_alerts",
        "schedule": crontab(hour=6, minute=30),
    },
}
