"""Maintenance plans router (US2 — T053)."""
import uuid
from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.dependencies.auth import require_admin, require_any_role
from src.models.maintenance import TriggerType
from src.services.maintenance_service import MaintenanceService

router = APIRouter(tags=["maintenance-plans"])


# ------------------------------------------------------------------
# Plans per asset
# ------------------------------------------------------------------

@router.get("/assets/{asset_id}/maintenance-plans")
async def list_maintenance_plans(
    asset_id: uuid.UUID,
    _user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    from sqlalchemy import select
    from src.models.maintenance import MaintenancePlan

    result = await db.execute(
        select(MaintenancePlan).where(MaintenancePlan.asset_id == asset_id)
    )
    plans = result.scalars().all()
    return [_plan_to_dict(p) for p in plans]


@router.post("/assets/{asset_id}/maintenance-plans", status_code=201)
async def create_maintenance_plan(
    asset_id: uuid.UUID,
    body: dict[str, Any],
    user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = MaintenanceService(db)
    plan = await service.create(asset_id, body, user.id)
    await db.commit()
    await db.refresh(plan)
    return _plan_to_dict(plan)


@router.patch("/maintenance-plans/{plan_id}")
async def update_maintenance_plan(
    plan_id: uuid.UUID,
    body: dict[str, Any],
    _user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = MaintenanceService(db)
    plan = await service.update(plan_id, body)
    await db.commit()
    await db.refresh(plan)
    return _plan_to_dict(plan)


# ------------------------------------------------------------------
# Schedule (Gantt)
# ------------------------------------------------------------------

@router.get("/plants/{plant_id}/maintenance-schedule")
async def get_maintenance_schedule(
    plant_id: uuid.UUID,
    date_from: date = Query(...),
    date_to: date = Query(...),
    asset_id: uuid.UUID | None = Query(None),
    _user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    service = MaintenanceService(db)
    return await service.get_schedule(plant_id, date_from, date_to, asset_id)


# ------------------------------------------------------------------
# Manual generation
# ------------------------------------------------------------------

@router.post("/maintenance-plans/{plan_id}/generate", status_code=201)
async def generate_work_order_from_plan(
    plan_id: uuid.UUID,
    _user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    from src.models.maintenance import MaintenancePlan
    from fastapi import HTTPException, status as http_status

    plan = await db.get(MaintenancePlan, plan_id)
    if not plan:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Plan not found")

    service = MaintenanceService(db)
    wo = await service.generate_work_order(plan)
    await db.commit()
    await db.refresh(wo)

    return {
        "id": str(wo.id),
        "number": wo.number,
        "status": wo.status,
        "title": wo.title,
        "asset_id": str(wo.asset_id),
        "maintenance_plan_id": str(wo.maintenance_plan_id),
    }


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _plan_to_dict(plan: Any) -> dict[str, Any]:
    return {
        "id": str(plan.id),
        "asset_id": str(plan.asset_id),
        "name": plan.name,
        "trigger_type": plan.trigger_type,
        "trigger_interval_days": plan.trigger_interval_days,
        "trigger_interval_hours": float(plan.trigger_interval_hours) if plan.trigger_interval_hours else None,
        "condition_description": plan.condition_description,
        "next_due_date": plan.next_due_date.isoformat() if plan.next_due_date else None,
        "active": plan.active,
    }
