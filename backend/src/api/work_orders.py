"""Work orders router (US2 — T054)."""
import uuid
from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.dependencies.auth import check_plant_access, require_admin, require_any_role, require_tech
from src.models.work_order import WorkOrderStatus, WorkOrderType
from src.models.user import Role
from src.services.work_order_service import WorkOrderService

router = APIRouter(tags=["work-orders"])


# ------------------------------------------------------------------
# List & create
# ------------------------------------------------------------------

@router.get("/plants/{plant_id}/work-orders")
async def list_work_orders(
    plant_id: uuid.UUID,
    status: WorkOrderStatus | None = Query(None),
    type: WorkOrderType | None = Query(None),
    asset_id: uuid.UUID | None = Query(None),
    priority_min: int | None = Query(None, ge=1, le=25),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    check_plant_access(current_user, plant_id)
    service = WorkOrderService(db)
    items, total = await service.list_work_orders(
        plant_id=plant_id,
        status_filter=status,
        type_filter=type,
        asset_id=asset_id,
        priority_min=priority_min,
        page=page,
        page_size=page_size,
    )
    return {
        "items": [_wo_summary(wo) for wo in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("/plants/{plant_id}/work-orders", status_code=201)
async def create_work_order(
    plant_id: uuid.UUID,
    body: dict[str, Any],
    current_user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    check_plant_access(current_user, plant_id)
    service = WorkOrderService(db)
    wo = await service.create_corrective(plant_id, body, reported_by=current_user.id)
    await db.commit()
    await db.refresh(wo)
    return _wo_summary(wo)


# ------------------------------------------------------------------
# Detail
# ------------------------------------------------------------------

@router.get("/work-orders/{work_order_id}")
async def get_work_order(
    work_order_id: uuid.UUID,
    _user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = WorkOrderService(db)
    wo = await service.get_detail(work_order_id)
    return _wo_detail(wo)


# ------------------------------------------------------------------
# State transition
# ------------------------------------------------------------------

@router.patch("/work-orders/{work_order_id}/transition")
async def transition_work_order(
    work_order_id: uuid.UUID,
    body: dict[str, Any],
    current_user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    target = WorkOrderStatus(body["target_status"])

    # Only administrators can close a WO
    if target == WorkOrderStatus.closed and current_user.role != Role.administrator:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can close a work order",
        )

    service = WorkOrderService(db)
    wo = await service.transition(
        work_order_id,
        target_status=target,
        notes=body.get("notes"),
        user_id=current_user.id,
    )
    await db.commit()
    await db.refresh(wo)
    return _wo_summary(wo)


# ------------------------------------------------------------------
# Edit
# ------------------------------------------------------------------

@router.patch("/work-orders/{work_order_id}")
async def update_work_order(
    work_order_id: uuid.UUID,
    body: dict[str, Any],
    _user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = WorkOrderService(db)
    wo = await service.update(work_order_id, body)
    await db.commit()
    await db.refresh(wo)
    return _wo_summary(wo)


# ------------------------------------------------------------------
# Labor entries
# ------------------------------------------------------------------

@router.post("/work-orders/{work_order_id}/labor", status_code=201)
async def add_labor_entry(
    work_order_id: uuid.UUID,
    body: dict[str, Any],
    current_user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = WorkOrderService(db)
    entry = await service.add_labor_entry(
        wo_id=work_order_id,
        user_id=current_user.id,
        hours=body["hours"],
        hourly_rate=body.get("hourly_rate", 0.0),
        entry_date=body["date"],
    )
    await db.commit()
    return {
        "id": str(entry.id),
        "work_order_id": str(entry.work_order_id),
        "user_id": str(entry.user_id),
        "hours": float(entry.hours),
        "hourly_rate": float(entry.hourly_rate),
        "date": entry.date.isoformat(),
    }


# ------------------------------------------------------------------
# Spare parts
# ------------------------------------------------------------------

@router.post("/work-orders/{work_order_id}/spare-parts", status_code=201)
async def consume_spare_parts(
    work_order_id: uuid.UUID,
    body: dict[str, Any],
    _user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = WorkOrderService(db)
    usage = await service.consume_spare_part(
        wo_id=work_order_id,
        repuesto_id=uuid.UUID(body["repuesto_id"]),
        quantity=body["quantity"],
    )
    await db.commit()
    return {
        "id": str(usage.id),
        "work_order_id": str(usage.work_order_id),
        "repuesto_id": str(usage.repuesto_id),
        "quantity": float(usage.quantity),
        "unit_cost_at_use": float(usage.unit_cost_at_use),
    }


# ------------------------------------------------------------------
# Failure modes
# ------------------------------------------------------------------

@router.post("/work-orders/{work_order_id}/failure-modes", status_code=201)
async def add_failure_mode(
    work_order_id: uuid.UUID,
    body: dict[str, Any],
    current_user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = WorkOrderService(db)
    fm = await service.add_failure_mode(
        wo_id=work_order_id,
        description=body["description"],
        root_cause=body.get("root_cause"),
        user_id=current_user.id,
    )
    await db.commit()
    return {
        "id": str(fm.id),
        "work_order_id": str(fm.work_order_id),
        "description": fm.description,
        "root_cause": fm.root_cause,
        "recorded_at": fm.recorded_at.isoformat(),
    }


# ------------------------------------------------------------------
# Serialization helpers
# ------------------------------------------------------------------

def _wo_summary(wo: Any) -> dict[str, Any]:
    asset_data = None
    if hasattr(wo, "asset") and wo.asset:
        asset_data = {"id": str(wo.asset.id), "tag": wo.asset.tag, "name": wo.asset.name}
    return {
        "id": str(wo.id),
        "number": wo.number,
        "asset": asset_data,
        "work_order_type": wo.work_order_type,
        "status": wo.status,
        "priority": wo.priority,
        "title": wo.title,
        "reported_at": wo.reported_at.isoformat(),
        "reported_by": str(wo.reported_by) if wo.reported_by else None,
    }


def _wo_detail(wo: Any) -> dict[str, Any]:
    base = _wo_summary(wo)
    base.update(
        {
            "impact": wo.impact,
            "probability": wo.probability,
            "description": wo.description,
            "diagnosis": wo.diagnosis,
            "result_notes": wo.result_notes,
            "started_at": wo.started_at.isoformat() if wo.started_at else None,
            "completed_at": wo.completed_at.isoformat() if wo.completed_at else None,
            "closed_at": wo.closed_at.isoformat() if wo.closed_at else None,
            "maintenance_plan_id": str(wo.maintenance_plan_id) if wo.maintenance_plan_id else None,
            "steps": [
                {
                    "id": str(s.id),
                    "sequence": s.sequence,
                    "description": s.description,
                    "completed": s.completed,
                    "completed_at": s.completed_at.isoformat() if s.completed_at else None,
                }
                for s in wo.steps
            ],
            "failure_modes": [
                {
                    "id": str(fm.id),
                    "description": fm.description,
                    "root_cause": fm.root_cause,
                    "recorded_at": fm.recorded_at.isoformat(),
                }
                for fm in wo.failure_modes
            ],
            "labor_entries": [
                {
                    "id": str(le.id),
                    "user_id": str(le.user_id),
                    "hours": float(le.hours),
                    "hourly_rate": float(le.hourly_rate),
                    "date": le.date.isoformat(),
                }
                for le in wo.labor_entries
            ],
            "spare_part_usages": [
                {
                    "id": str(u.id),
                    "repuesto_id": str(u.repuesto_id),
                    "quantity": float(u.quantity),
                    "unit_cost_at_use": float(u.unit_cost_at_use),
                }
                for u in wo.spare_part_usages
            ],
        }
    )
    return base
