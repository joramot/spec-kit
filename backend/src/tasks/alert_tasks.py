"""Celery tasks: daily alert detection. (T066 — US3)"""
import asyncio

from src.tasks.celery_app import celery_app


@celery_app.task(name="src.tasks.alert_tasks.detect_and_dispatch_alerts")
def detect_and_dispatch_alerts() -> dict:
    """Detect warranty expiry, maintenance due, stock low alerts. (T066)"""
    return asyncio.run(_async_detect())


async def _async_detect() -> dict:
    from src.core.database import async_session_factory
    from src.services.alert_service import AlertService
    from src.tasks.email_tasks import send_alert_email

    async with async_session_factory() as session:
        service = AlertService(session)
        warranty = await service.detect_warranty_expiry()
        maintenance = await service.detect_maintenance_due()
        stock = await service.detect_stock_low()
        await session.commit()

    all_events = warranty + maintenance + stock
    # Enqueue email tasks for new events
    for event in all_events:
        if not event.email_sent:
            send_alert_email.delay(str(event.id))

    return {
        "warranty_alerts": len(warranty),
        "maintenance_alerts": len(maintenance),
        "stock_alerts": len(stock),
    }
