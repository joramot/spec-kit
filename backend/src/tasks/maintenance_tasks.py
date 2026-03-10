"""Celery tasks: periodic preventive work order generation. (T052 — US2)"""
import asyncio

from src.tasks.celery_app import celery_app


@celery_app.task(name="src.tasks.maintenance_tasks.check_and_generate_work_orders")
def check_and_generate_work_orders() -> dict:
    """Scan active maintenance plans and generate preventive WOs when due. (T052)"""
    return asyncio.run(_async_check_and_generate())


async def _async_check_and_generate() -> dict:
    from src.core.database import async_session_factory
    from src.services.maintenance_service import MaintenanceService

    async with async_session_factory() as session:
        service = MaintenanceService(session)
        generated = await service.evaluate_triggers()
        await session.commit()

    return {"generated_count": len(generated), "work_order_ids": [str(wo.id) for wo in generated]}
