"""Celery tasks: email alert dispatch. (T067 — US3)"""
import asyncio

from src.tasks.celery_app import celery_app


@celery_app.task(name="src.tasks.email_tasks.send_alert_email")
def send_alert_email(alert_event_id: str) -> dict:
    """Send email for an AlertEvent and mark email_sent=True. (T067)"""
    return asyncio.run(_async_send_email(alert_event_id))


async def _async_send_email(alert_event_id: str) -> dict:
    import uuid
    from datetime import datetime, timezone

    from src.core.database import async_session_factory
    from src.models.alert import AlertEvent

    async with async_session_factory() as session:
        event = await session.get(AlertEvent, uuid.UUID(alert_event_id))
        if not event or event.email_sent:
            return {"skipped": True, "reason": "not found or already sent"}

        # Build plain-text alert message
        message_body = (
            f"ALERTA EAM: {event.alert_type.upper()}\n\n"
            f"Tipo: {event.alert_type}\n"
            f"Entidad: {event.entity_type} — {event.entity_id}\n"
            f"Planta: {event.plant_id}\n"
            f"Mensaje: {event.message}\n"
            f"Generado: {event.triggered_at.isoformat()}\n"
        )

        try:
            from src.core.config import settings
            from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

            conf = ConnectionConfig(
                MAIL_USERNAME=settings.mail_username,
                MAIL_PASSWORD=settings.mail_password,
                MAIL_FROM=settings.mail_from,
                MAIL_PORT=settings.mail_port,
                MAIL_SERVER=settings.mail_server,
                MAIL_FROM_NAME="EAM Alertas",
                MAIL_STARTTLS=True,
                MAIL_SSL_TLS=False,
                USE_CREDENTIALS=True,
            )

            mail_msg = MessageSchema(
                subject=f"[EAM] {event.alert_type}: {event.message[:60]}",
                recipients=[settings.mail_from],  # In production: load recipient list from config/user prefs
                body=message_body,
                subtype=MessageType.plain,
            )

            fm = FastMail(conf)
            await fm.send_message(mail_msg)
        except Exception:
            # Log failure but don't retry indefinitely — alert record stays with email_sent=False
            return {"sent": False, "alert_id": alert_event_id}

        event.email_sent = True
        event.email_sent_at = datetime.now(tz=timezone.utc)
        await session.commit()

    return {"sent": True, "alert_id": alert_event_id}
