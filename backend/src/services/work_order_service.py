"""WorkOrderService — work order lifecycle management (US2 — T051)."""
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.asset import Asset, AssetStatus
from src.models.inventory import Repuesto
from src.models.work_order import ALLOWED_TRANSITIONS, WorkOrder, WorkOrderStatus, WorkOrderType
from src.models.work_order_detail import FailureMode, LaborEntry, SparePartUsage, WorkOrderStep


class WorkOrderService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------

    async def create_corrective(
        self, plant_id: uuid.UUID, data: dict[str, Any], reported_by: uuid.UUID
    ) -> WorkOrder:
        """Create a corrective WO. Rejects Baja/Inactivo assets."""
        asset = await self.db.get(Asset, data["asset_id"])
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
        if asset.status == AssetStatus.baja:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot create work order for a Baja/Inactivo asset",
            )

        number = await self._next_wo_number(plant_id)
        wo = WorkOrder(
            number=number,
            plant_id=plant_id,
            work_order_type=WorkOrderType.corrective,
            status=WorkOrderStatus.registered,
            reported_by=reported_by,
            **data,
        )
        self.db.add(wo)
        await self.db.flush()
        return wo

    # ------------------------------------------------------------------
    # State machine
    # ------------------------------------------------------------------

    async def transition(
        self, wo_id: uuid.UUID, target_status: WorkOrderStatus, notes: str | None, user_id: uuid.UUID
    ) -> WorkOrder:
        """Advance WO state. Enforces allowed transitions and business rules."""
        wo = await self._get_or_404(wo_id)
        allowed = ALLOWED_TRANSITIONS.get(wo.status, set())
        if target_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Transition from '{wo.status}' to '{target_status}' is not allowed",
            )

        # Corrective WO must have at least one failure mode before completing
        if (
            target_status == WorkOrderStatus.completed
            and wo.work_order_type == WorkOrderType.corrective
        ):
            fm_result = await self.db.execute(
                select(FailureMode).where(FailureMode.work_order_id == wo_id)
            )
            if not fm_result.scalars().first():
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Corrective work order requires at least one failure mode before completion",
                )

        now = datetime.now(tz=timezone.utc)
        if target_status == WorkOrderStatus.in_execution:
            wo.started_at = now
        elif target_status == WorkOrderStatus.completed:
            wo.completed_at = now
        elif target_status == WorkOrderStatus.closed:
            wo.closed_at = now

        if notes:
            if target_status in (WorkOrderStatus.in_execution, WorkOrderStatus.in_diagnosis):
                wo.diagnosis = notes
            else:
                wo.result_notes = notes

        wo.status = target_status
        await self.db.flush()
        return wo

    # ------------------------------------------------------------------
    # Edit (fields only, not state)
    # ------------------------------------------------------------------

    async def update(self, wo_id: uuid.UUID, data: dict[str, Any]) -> WorkOrder:
        """Update editable fields. Locked when closed or cancelled."""
        wo = await self._get_or_404(wo_id)
        if wo.status in (WorkOrderStatus.closed, WorkOrderStatus.cancelled):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot edit a closed or cancelled work order",
            )
        allowed_fields = {"title", "description", "diagnosis", "result_notes", "impact", "probability"}
        for key, value in data.items():
            if key in allowed_fields:
                setattr(wo, key, value)
        await self.db.flush()
        return wo

    # ------------------------------------------------------------------
    # Labor entries
    # ------------------------------------------------------------------

    async def add_labor_entry(
        self, wo_id: uuid.UUID, user_id: uuid.UUID, hours: float, hourly_rate: float, entry_date: Any
    ) -> LaborEntry:
        wo = await self._get_or_404(wo_id)
        if wo.status in (WorkOrderStatus.closed, WorkOrderStatus.cancelled):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot add labor to a closed or cancelled work order",
            )
        entry = LaborEntry(
            work_order_id=wo_id,
            user_id=user_id,
            hours=hours,
            hourly_rate=hourly_rate,
            date=entry_date,
        )
        self.db.add(entry)
        await self.db.flush()
        return entry

    # ------------------------------------------------------------------
    # Spare parts consumption
    # ------------------------------------------------------------------

    async def consume_spare_part(
        self, wo_id: uuid.UUID, repuesto_id: uuid.UUID, quantity: float
    ) -> SparePartUsage:
        wo = await self._get_or_404(wo_id)
        if wo.status in (WorkOrderStatus.closed, WorkOrderStatus.cancelled):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot consume spare parts for a closed or cancelled work order",
            )

        repuesto = await self.db.get(Repuesto, repuesto_id)
        if not repuesto:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repuesto not found")
        if repuesto.stock_current < quantity:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Insufficient stock: available {repuesto.stock_current}, requested {quantity}",
            )

        usage = SparePartUsage(
            work_order_id=wo_id,
            repuesto_id=repuesto_id,
            quantity=quantity,
            unit_cost_at_use=repuesto.unit_cost,  # snapshot
        )
        repuesto.stock_current = repuesto.stock_current - quantity
        self.db.add(usage)
        await self.db.flush()
        return usage

    # ------------------------------------------------------------------
    # Failure modes
    # ------------------------------------------------------------------

    async def add_failure_mode(
        self, wo_id: uuid.UUID, description: str, root_cause: str | None, user_id: uuid.UUID
    ) -> FailureMode:
        wo = await self._get_or_404(wo_id)
        fm = FailureMode(
            work_order_id=wo_id,
            asset_id=wo.asset_id,
            description=description,
            root_cause=root_cause,
            recorded_at=datetime.now(tz=timezone.utc),
            recorded_by=user_id,
        )
        self.db.add(fm)
        await self.db.flush()
        return fm

    # ------------------------------------------------------------------
    # Steps
    # ------------------------------------------------------------------

    async def add_step(self, wo_id: uuid.UUID, sequence: int, description: str) -> WorkOrderStep:
        await self._get_or_404(wo_id)
        step = WorkOrderStep(work_order_id=wo_id, sequence=sequence, description=description)
        self.db.add(step)
        await self.db.flush()
        return step

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    async def get_detail(self, wo_id: uuid.UUID) -> WorkOrder:
        """Load WO with all sub-entities eagerly."""
        result = await self.db.execute(
            select(WorkOrder)
            .where(WorkOrder.id == wo_id)
            .options(
                selectinload(WorkOrder.steps),
                selectinload(WorkOrder.failure_modes),
                selectinload(WorkOrder.labor_entries),
                selectinload(WorkOrder.spare_part_usages),
                selectinload(WorkOrder.asset),
            )
        )
        wo = result.scalars().first()
        if not wo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")
        return wo

    async def list_work_orders(
        self,
        plant_id: uuid.UUID,
        status_filter: WorkOrderStatus | None = None,
        type_filter: WorkOrderType | None = None,
        asset_id: uuid.UUID | None = None,
        priority_min: int | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[WorkOrder], int]:
        query = select(WorkOrder).where(WorkOrder.plant_id == plant_id)
        if status_filter:
            query = query.where(WorkOrder.status == status_filter)
        if type_filter:
            query = query.where(WorkOrder.work_order_type == type_filter)
        if asset_id:
            query = query.where(WorkOrder.asset_id == asset_id)
        if priority_min is not None:
            query = query.where(WorkOrder.priority >= priority_min)

        count_result = await self.db.execute(
            select(WorkOrder.id).where(WorkOrder.plant_id == plant_id)
        )
        total = len(count_result.scalars().all())

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query.options(selectinload(WorkOrder.asset)))
        return list(result.scalars().all()), total

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _get_or_404(self, wo_id: uuid.UUID) -> WorkOrder:
        wo = await self.db.get(WorkOrder, wo_id)
        if not wo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")
        return wo

    async def _next_wo_number(self, plant_id: uuid.UUID) -> str:
        year = datetime.now().year
        result = await self.db.execute(
            select(WorkOrder).where(
                WorkOrder.plant_id == plant_id,
                WorkOrder.number.like(f"OT-{year}-%"),
            )
        )
        count = len(result.scalars().all())
        return f"OT-{year}-{count + 1:05d}"
