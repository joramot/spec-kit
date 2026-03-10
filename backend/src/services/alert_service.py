"""AlertService — detect and create alert events (US3 — T065)."""
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.alert import AlertEvent, AlertEntityType, AlertType
from src.models.asset import Asset, AssetStatus
from src.models.inventory import Repuesto
from src.models.maintenance import MaintenancePlan
from src.models.work_order import WorkOrder, WorkOrderStatus

# 24-hour cooldown to prevent alert spam (spec FR-016)
ALERT_COOLDOWN_HOURS = 24
# Warranty alert lead time — 30 days before expiry (spec FR-016)
WARRANTY_LEAD_DAYS = 30


class AlertService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def detect_warranty_expiry(self) -> list[AlertEvent]:
        """Detect assets whose warranty expires within WARRANTY_LEAD_DAYS days."""
        today = date.today()
        threshold = today + timedelta(days=WARRANTY_LEAD_DAYS)

        result = await self.db.execute(
            select(Asset).where(
                Asset.status == AssetStatus.activo,
                Asset.warranty_expiry.isnot(None),
                Asset.warranty_expiry <= threshold.isoformat(),
                Asset.warranty_expiry >= today.isoformat(),
            )
        )
        assets = result.scalars().all()

        events: list[AlertEvent] = []
        for asset in assets:
            if await self._is_duplicate(AlertType.warranty_expiry, AlertEntityType.asset, asset.id):
                continue
            event = AlertEvent(
                alert_type=AlertType.warranty_expiry,
                entity_type=AlertEntityType.asset,
                entity_id=asset.id,
                plant_id=asset.plant_id,
                message=f"Garantía del activo '{asset.tag}' vence el {asset.warranty_expiry}",
                triggered_at=datetime.now(tz=timezone.utc),
            )
            self.db.add(event)
            events.append(event)

        return events

    async def detect_maintenance_due(self) -> list[AlertEvent]:
        """Detect active maintenance plans overdue with no open WO."""
        today = date.today()

        result = await self.db.execute(
            select(MaintenancePlan).where(
                MaintenancePlan.active.is_(True),
                MaintenancePlan.next_due_date < today,
            )
        )
        plans = result.scalars().all()

        events: list[AlertEvent] = []
        for plan in plans:
            # Check if an open WO already exists for this plan
            open_wo = await self.db.execute(
                select(WorkOrder.id).where(
                    WorkOrder.maintenance_plan_id == plan.id,
                    WorkOrder.status.notin_(
                        [WorkOrderStatus.completed, WorkOrderStatus.closed, WorkOrderStatus.cancelled]
                    ),
                )
            )
            if open_wo.scalars().first():
                continue

            if await self._is_duplicate(AlertType.maintenance_due, AlertEntityType.maintenance_plan, plan.id):
                continue

            # Get plant_id via asset
            asset = await self.db.get(Asset, plan.asset_id)
            if not asset:
                continue

            event = AlertEvent(
                alert_type=AlertType.maintenance_due,
                entity_type=AlertEntityType.maintenance_plan,
                entity_id=plan.id,
                plant_id=asset.plant_id,
                message=f"Plan '{plan.name}' venció el {plan.next_due_date} sin OT generada",
                triggered_at=datetime.now(tz=timezone.utc),
            )
            self.db.add(event)
            events.append(event)

        return events

    async def detect_stock_low(self) -> list[AlertEvent]:
        """Detect spare parts at or below stock_min."""
        result = await self.db.execute(
            select(Repuesto).where(Repuesto.stock_current <= Repuesto.stock_min)
        )
        repuestos = result.scalars().all()

        events: list[AlertEvent] = []
        for repuesto in repuestos:
            if await self._is_duplicate(AlertType.stock_low, AlertEntityType.repuesto, repuesto.id):
                continue

            # For stock alerts, use the organization's first plant_id (alert is org-level)
            # In practice the AlertList endpoint filters by plant_id so we store the org-level
            # entity; plant_id is derived from the requesting user in the API layer.
            # Use a sentinel UUID for cross-plant stock alerts — the API layer filters by org.
            # For now we look up a plant through an asset that uses this repuesto via BOM.
            from src.models.inventory import BOMItem
            bom = await self.db.execute(
                select(BOMItem).where(BOMItem.repuesto_id == repuesto.id).limit(1)
            )
            bom_row = bom.scalars().first()
            if bom_row:
                asset = await self.db.get(Asset, bom_row.asset_id)
                plant_id = asset.plant_id if asset else None
            else:
                plant_id = None

            if not plant_id:
                continue

            event = AlertEvent(
                alert_type=AlertType.stock_low,
                entity_type=AlertEntityType.repuesto,
                entity_id=repuesto.id,
                plant_id=plant_id,
                message=(
                    f"Stock bajo: '{repuesto.name}' ({repuesto.part_number}) "
                    f"— actual {repuesto.stock_current}, mínimo {repuesto.stock_min}"
                ),
                triggered_at=datetime.now(tz=timezone.utc),
            )
            self.db.add(event)
            events.append(event)

        return events

    async def list_alerts(
        self,
        plant_id: uuid.UUID,
        acknowledged: bool = False,
        alert_type: AlertType | None = None,
    ) -> list[dict[str, Any]]:
        query = select(AlertEvent).where(AlertEvent.plant_id == plant_id)
        if not acknowledged:
            query = query.where(AlertEvent.acknowledged_at.is_(None))
        if alert_type:
            query = query.where(AlertEvent.alert_type == alert_type)
        query = query.order_by(AlertEvent.triggered_at.desc())

        result = await self.db.execute(query)
        events = result.scalars().all()
        return [self._to_dict(e) for e in events]

    async def acknowledge(self, alert_id: uuid.UUID, user_id: uuid.UUID) -> dict[str, Any]:
        from fastapi import HTTPException, status
        event = await self.db.get(AlertEvent, alert_id)
        if not event:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
        event.acknowledged_at = datetime.now(tz=timezone.utc)
        event.acknowledged_by = user_id
        await self.db.flush()
        return self._to_dict(event)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _is_duplicate(
        self, alert_type: AlertType, entity_type: AlertEntityType, entity_id: uuid.UUID
    ) -> bool:
        """Return True if a recent alert for this entity exists within the cooldown window."""
        cutoff = datetime.now(tz=timezone.utc) - timedelta(hours=ALERT_COOLDOWN_HOURS)
        result = await self.db.execute(
            select(AlertEvent.id).where(
                AlertEvent.alert_type == alert_type,
                AlertEvent.entity_type == entity_type,
                AlertEvent.entity_id == entity_id,
                AlertEvent.triggered_at >= cutoff,
            ).limit(1)
        )
        return result.scalars().first() is not None

    @staticmethod
    def _to_dict(event: AlertEvent) -> dict[str, Any]:
        return {
            "id": str(event.id),
            "alert_type": event.alert_type,
            "entity_type": event.entity_type,
            "entity_id": str(event.entity_id),
            "plant_id": str(event.plant_id),
            "message": event.message,
            "triggered_at": event.triggered_at.isoformat(),
            "acknowledged_at": event.acknowledged_at.isoformat() if event.acknowledged_at else None,
            "acknowledged_by": str(event.acknowledged_by) if event.acknowledged_by else None,
            "email_sent": event.email_sent,
        }
