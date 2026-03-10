"""MaintenanceService — maintenance plan management and WO generation (US2 — T050)."""
import uuid
from datetime import date, timedelta
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.asset import Asset, AssetStatus
from src.models.maintenance import MaintenancePlan, TriggerType
from src.models.work_order import WorkOrder, WorkOrderStatus, WorkOrderType


class MaintenanceService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ------------------------------------------------------------------
    # Plan CRUD
    # ------------------------------------------------------------------

    async def create(self, asset_id: uuid.UUID, data: dict[str, Any], user_id: uuid.UUID) -> MaintenancePlan:
        """Create a maintenance plan for an active asset."""
        asset = await self.db.get(Asset, asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
        if asset.status == AssetStatus.baja:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot create maintenance plan for a Baja/Inactivo asset",
            )
        self._validate_trigger_fields(data)

        plan = MaintenancePlan(asset_id=asset_id, **data)
        plan.next_due_date = self._compute_initial_due_date(plan)
        self.db.add(plan)
        await self.db.flush()
        return plan

    async def update(self, plan_id: uuid.UUID, data: dict[str, Any]) -> MaintenancePlan:
        """Update plan fields or toggle active."""
        plan = await self._get_or_404(plan_id)
        for key, value in data.items():
            setattr(plan, key, value)
        self._validate_trigger_fields(
            {
                "trigger_type": plan.trigger_type,
                "trigger_interval_days": plan.trigger_interval_days,
                "trigger_interval_hours": plan.trigger_interval_hours,
                "condition_description": plan.condition_description,
            }
        )
        await self.db.flush()
        return plan

    async def deactivate(self, plan_id: uuid.UUID) -> MaintenancePlan:
        plan = await self._get_or_404(plan_id)
        plan.active = False
        await self.db.flush()
        return plan

    # ------------------------------------------------------------------
    # Schedule / trigger evaluation
    # ------------------------------------------------------------------

    async def evaluate_triggers(self) -> list[WorkOrder]:
        """Scan all active plans due today or earlier and generate WOs."""
        today = date.today()
        result = await self.db.execute(
            select(MaintenancePlan).where(
                MaintenancePlan.active.is_(True),
                MaintenancePlan.next_due_date <= today,
            )
        )
        plans: list[MaintenancePlan] = list(result.scalars().all())

        generated: list[WorkOrder] = []
        for plan in plans:
            # Skip if an open preventive WO already exists for this plan
            existing = await self.db.execute(
                select(WorkOrder).where(
                    WorkOrder.maintenance_plan_id == plan.id,
                    WorkOrder.status.notin_(
                        [WorkOrderStatus.completed, WorkOrderStatus.closed, WorkOrderStatus.cancelled]
                    ),
                )
            )
            if existing.scalars().first():
                continue

            wo = await self.generate_work_order(plan)
            generated.append(wo)

        return generated

    async def generate_work_order(self, plan: MaintenancePlan) -> WorkOrder:
        """Create a preventive WO from a plan and advance next_due_date."""
        from datetime import datetime, timezone

        asset = await self.db.get(Asset, plan.asset_id)
        number = await self._next_wo_number(asset.plant_id)

        wo = WorkOrder(
            number=number,
            plant_id=asset.plant_id,
            asset_id=plan.asset_id,
            work_order_type=WorkOrderType.preventive,
            status=WorkOrderStatus.registered,
            title=f"PM: {plan.name}",
            description=f"Trabajo preventivo generado automáticamente desde plan: {plan.name}",
            reported_at=datetime.now(tz=timezone.utc),
            maintenance_plan_id=plan.id,
        )
        self.db.add(wo)

        # Advance next_due_date
        plan.next_due_date = self._advance_due_date(plan)
        await self.db.flush()
        return wo

    async def get_schedule(
        self,
        plant_id: uuid.UUID,
        date_from: date,
        date_to: date,
        asset_id: uuid.UUID | None = None,
    ) -> list[dict[str, Any]]:
        """Return maintenance schedule entries for Gantt view."""
        query = (
            select(MaintenancePlan, Asset)
            .join(Asset, MaintenancePlan.asset_id == Asset.id)
            .where(
                Asset.plant_id == plant_id,
                MaintenancePlan.active.is_(True),
                MaintenancePlan.next_due_date >= date_from,
                MaintenancePlan.next_due_date <= date_to,
            )
        )
        if asset_id:
            query = query.where(MaintenancePlan.asset_id == asset_id)

        result = await self.db.execute(query)
        rows = result.all()

        schedule = []
        for plan, asset in rows:
            # Find linked open WO if any
            wo_result = await self.db.execute(
                select(WorkOrder.id, WorkOrder.status).where(
                    WorkOrder.maintenance_plan_id == plan.id,
                    WorkOrder.status.notin_(
                        [WorkOrderStatus.completed, WorkOrderStatus.closed, WorkOrderStatus.cancelled]
                    ),
                )
            )
            wo_row = wo_result.first()
            schedule.append(
                {
                    "id": str(plan.id),
                    "plan_id": str(plan.id),
                    "asset_id": str(asset.id),
                    "asset_name": asset.name,
                    "asset_tag": asset.tag,
                    "title": plan.name,
                    "due_date": plan.next_due_date.isoformat() if plan.next_due_date else None,
                    "status": "generated" if wo_row else "planned",
                    "work_order_id": str(wo_row[0]) if wo_row else None,
                }
            )
        return schedule

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _get_or_404(self, plan_id: uuid.UUID) -> MaintenancePlan:
        plan = await self.db.get(MaintenancePlan, plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maintenance plan not found")
        return plan

    def _validate_trigger_fields(self, data: dict[str, Any]) -> None:
        trigger_type = data.get("trigger_type")
        if trigger_type == TriggerType.time and not data.get("trigger_interval_days"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="trigger_interval_days is required for trigger_type=time",
            )
        if trigger_type == TriggerType.usage and not data.get("trigger_interval_hours"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="trigger_interval_hours is required for trigger_type=usage",
            )
        if trigger_type == TriggerType.condition and not data.get("condition_description"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="condition_description is required for trigger_type=condition",
            )

    def _compute_initial_due_date(self, plan: MaintenancePlan) -> date | None:
        today = date.today()
        if plan.trigger_type == TriggerType.time and plan.trigger_interval_days:
            return today + timedelta(days=int(plan.trigger_interval_days))
        # usage/condition: due date must be set manually or by usage tracking
        return None

    def _advance_due_date(self, plan: MaintenancePlan) -> date | None:
        current = plan.next_due_date or date.today()
        if plan.trigger_type == TriggerType.time and plan.trigger_interval_days:
            return current + timedelta(days=int(plan.trigger_interval_days))
        return None

    async def _next_wo_number(self, plant_id: uuid.UUID) -> str:
        """Generate next sequential WO number OT-YYYY-NNNNN scoped to plant."""
        from datetime import datetime
        year = datetime.now().year
        result = await self.db.execute(
            select(WorkOrder).where(
                WorkOrder.plant_id == plant_id,
                WorkOrder.number.like(f"OT-{year}-%"),
            )
        )
        count = len(result.scalars().all())
        return f"OT-{year}-{count + 1:05d}"
