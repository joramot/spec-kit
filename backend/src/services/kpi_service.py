"""KPIService — MTBF/MTTR/availability and dashboard aggregation (US3 — T063)."""
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.work_order import WorkOrder, WorkOrderStatus, WorkOrderType
from src.models.maintenance import MaintenancePlan


class KPIService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def compute_reliability(
        self,
        plant_id: uuid.UUID,
        date_from: date,
        date_to: date,
        asset_id: uuid.UUID | None = None,
    ) -> dict[str, Any]:
        """Run MTBF/MTTR window-function SQL per data-model.md spec.

        Assets with failure_count < 3 are omitted (statistically insufficient).
        """
        # Use raw SQL for the LAG() window function — SQLAlchemy ORM doesn't support
        # window functions cleanly for this pattern.
        sql = text(
            """
            WITH failure_orders AS (
                SELECT
                    wo.id,
                    wo.asset_id,
                    a.tag      AS asset_tag,
                    a.name     AS asset_name,
                    wo.reported_at   AS failure_start,
                    wo.completed_at  AS repair_end,
                    EXTRACT(EPOCH FROM (wo.completed_at - wo.reported_at)) / 3600.0 AS repair_hours
                FROM work_order wo
                JOIN asset a ON a.id = wo.asset_id
                WHERE wo.work_order_type = 'corrective'
                  AND wo.status IN ('completed', 'closed')
                  AND wo.completed_at IS NOT NULL
                  AND wo.plant_id = :plant_id
                  AND wo.reported_at BETWEEN :date_from AND :date_to
                  AND (:asset_id IS NULL OR wo.asset_id = :asset_id::uuid)
            ),
            with_gaps AS (
                SELECT
                    asset_id, asset_tag, asset_name,
                    failure_start, repair_end, repair_hours,
                    EXTRACT(EPOCH FROM (
                        failure_start
                        - LAG(repair_end) OVER (PARTITION BY asset_id ORDER BY failure_start)
                    )) / 3600.0 AS uptime_hours
                FROM failure_orders
            )
            SELECT
                asset_id,
                asset_tag,
                asset_name,
                COUNT(*)                       AS failure_count,
                AVG(uptime_hours)              AS mtbf_hours,
                AVG(repair_hours)              AS mttr_hours,
                AVG(uptime_hours) /
                    NULLIF(AVG(uptime_hours) + AVG(repair_hours), 0) AS availability
            FROM with_gaps
            WHERE uptime_hours IS NOT NULL
            GROUP BY asset_id, asset_tag, asset_name
            HAVING COUNT(*) >= 3
            ORDER BY failure_count DESC
            """
        )

        result = await self.db.execute(
            sql,
            {
                "plant_id": str(plant_id),
                "date_from": date_from.isoformat(),
                "date_to": date_to.isoformat(),
                "asset_id": str(asset_id) if asset_id else None,
            },
        )
        rows = result.mappings().all()

        return {
            "date_from": date_from.isoformat(),
            "date_to": date_to.isoformat(),
            "assets": [
                {
                    "asset_id": str(row["asset_id"]),
                    "asset_tag": row["asset_tag"],
                    "asset_name": row["asset_name"],
                    "failure_count": row["failure_count"],
                    "mtbf_hours": round(float(row["mtbf_hours"] or 0), 2),
                    "mttr_hours": round(float(row["mttr_hours"] or 0), 2),
                    "availability": round(float(row["availability"] or 0), 4),
                }
                for row in rows
            ],
        }

    async def get_dashboard_summary(
        self, plant_id: uuid.UUID, period: str = "month"
    ) -> dict[str, Any]:
        """Aggregate WO counts, avg availability, upcoming maintenance, open alerts."""
        now = datetime.now(tz=timezone.utc)
        if period == "week":
            period_start = now - timedelta(days=7)
        elif period == "quarter":
            period_start = now - timedelta(days=90)
        else:
            period_start = now - timedelta(days=30)

        # WO counts by status
        wo_result = await self.db.execute(
            select(WorkOrder.status, func.count(WorkOrder.id).label("cnt"))
            .where(WorkOrder.plant_id == plant_id)
            .group_by(WorkOrder.status)
        )
        status_counts: dict[str, int] = {row.status: row.cnt for row in wo_result}

        # Completed this period
        completed_this_period = await self.db.execute(
            select(func.count(WorkOrder.id)).where(
                WorkOrder.plant_id == plant_id,
                WorkOrder.status.in_([WorkOrderStatus.completed, WorkOrderStatus.closed]),
                WorkOrder.completed_at >= period_start,
            )
        )
        completed_count = completed_this_period.scalar() or 0

        # Upcoming maintenance in 30d
        thirty_days = (now + timedelta(days=30)).date()
        upcoming = await self.db.execute(
            select(func.count(MaintenancePlan.id)).where(
                MaintenancePlan.active.is_(True),
                MaintenancePlan.next_due_date <= thirty_days,
            )
        )
        upcoming_count = upcoming.scalar() or 0

        # Open alerts
        from sqlalchemy import and_
        from src.models.alert import AlertEvent
        open_alerts = await self.db.execute(
            select(func.count(AlertEvent.id)).where(
                AlertEvent.plant_id == plant_id,
                AlertEvent.acknowledged_at.is_(None),
            )
        )
        open_alerts_count = open_alerts.scalar() or 0

        return {
            "period": period,
            "work_orders": {
                "registered": status_counts.get(WorkOrderStatus.registered, 0),
                "in_diagnosis": status_counts.get(WorkOrderStatus.in_diagnosis, 0),
                "in_execution": status_counts.get(WorkOrderStatus.in_execution, 0),
                "completed_this_period": completed_count,
                "overdue": 0,  # requires business rule definition for "overdue"
            },
            "availability_avg": None,  # computed on demand via reliability endpoint
            "upcoming_maintenance_30d": upcoming_count,
            "open_alerts": open_alerts_count,
        }
