"""ReportService — cost report generation (US3 — T064)."""
import csv
import io
import uuid
from datetime import date
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.asset import Asset
from src.models.work_order import WorkOrder, WorkOrderStatus
from src.models.work_order_detail import LaborEntry, SparePartUsage


class ReportService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def generate_cost_report(
        self,
        plant_id: uuid.UUID,
        date_from: date,
        date_to: date,
        asset_id: uuid.UUID | None = None,
    ) -> dict[str, Any]:
        """Compute Σ(labor cost) + Σ(spare parts cost) per asset in date range.

        Formula per spec FR-020:
        - labor_cost = Σ(LaborEntry.hours × LaborEntry.hourly_rate)
        - spare_parts_cost = Σ(SparePartUsage.quantity × SparePartUsage.unit_cost_at_use)
        No tax, overhead, or indirect cost additions.
        """
        # Labor costs per work order
        labor_q = (
            select(
                WorkOrder.asset_id,
                func.sum(LaborEntry.hours * LaborEntry.hourly_rate).label("labor_cost"),
                func.count(LaborEntry.id.distinct()).label("labor_entries"),
            )
            .join(LaborEntry, LaborEntry.work_order_id == WorkOrder.id)
            .where(
                WorkOrder.plant_id == plant_id,
                WorkOrder.reported_at >= date_from.isoformat(),
                WorkOrder.reported_at <= date_to.isoformat(),
            )
            .group_by(WorkOrder.asset_id)
        )
        if asset_id:
            labor_q = labor_q.where(WorkOrder.asset_id == asset_id)

        labor_result = await self.db.execute(labor_q)
        labor_by_asset = {str(r.asset_id): float(r.labor_cost or 0) for r in labor_result}

        # Spare parts costs per work order
        spare_q = (
            select(
                WorkOrder.asset_id,
                func.sum(SparePartUsage.quantity * SparePartUsage.unit_cost_at_use).label("spare_cost"),
                func.count(WorkOrder.id.distinct()).label("wo_count"),
            )
            .join(SparePartUsage, SparePartUsage.work_order_id == WorkOrder.id)
            .where(
                WorkOrder.plant_id == plant_id,
                WorkOrder.reported_at >= date_from.isoformat(),
                WorkOrder.reported_at <= date_to.isoformat(),
            )
            .group_by(WorkOrder.asset_id)
        )
        if asset_id:
            spare_q = spare_q.where(WorkOrder.asset_id == asset_id)

        spare_result = await self.db.execute(spare_q)
        spare_by_asset = {str(r.asset_id): (float(r.spare_cost or 0), r.wo_count) for r in spare_result}

        # WO counts per asset (for assets without spare parts)
        wo_q = (
            select(WorkOrder.asset_id, func.count(WorkOrder.id).label("cnt"))
            .where(
                WorkOrder.plant_id == plant_id,
                WorkOrder.reported_at >= date_from.isoformat(),
                WorkOrder.reported_at <= date_to.isoformat(),
            )
            .group_by(WorkOrder.asset_id)
        )
        if asset_id:
            wo_q = wo_q.where(WorkOrder.asset_id == asset_id)
        wo_result = await self.db.execute(wo_q)
        wo_counts = {str(r.asset_id): r.cnt for r in wo_result}

        # Union all asset IDs
        all_ids = set(labor_by_asset) | set(spare_by_asset) | set(wo_counts)

        # Fetch asset info
        assets_result = await self.db.execute(
            select(Asset.id, Asset.tag, Asset.name).where(
                Asset.id.in_([uuid.UUID(aid) for aid in all_ids])
            )
        )
        asset_info = {str(r.id): (r.tag, r.name) for r in assets_result}

        asset_rows = []
        total_cost = 0.0
        for aid in sorted(all_ids):
            tag, name = asset_info.get(aid, ("?", "?"))
            labor = labor_by_asset.get(aid, 0.0)
            spare, wo_c = spare_by_asset.get(aid, (0.0, wo_counts.get(aid, 0)))
            tot = labor + spare
            total_cost += tot
            asset_rows.append(
                {
                    "asset_id": aid,
                    "asset_tag": tag,
                    "asset_name": name,
                    "labor_cost": round(labor, 2),
                    "spare_parts_cost": round(spare, 2),
                    "total_cost": round(tot, 2),
                    "work_order_count": wo_counts.get(aid, 0),
                }
            )

        return {
            "date_from": date_from.isoformat(),
            "date_to": date_to.isoformat(),
            "total_cost": round(total_cost, 2),
            "assets": asset_rows,
        }

    def format_csv(self, report: dict[str, Any]) -> str:
        """Serialize cost report to RFC 4180 CSV."""
        output = io.StringIO()
        fieldnames = [
            "asset_id",
            "asset_tag",
            "asset_name",
            "labor_cost",
            "spare_parts_cost",
            "total_cost",
            "work_order_count",
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\r\n")
        writer.writeheader()
        for row in report["assets"]:
            writer.writerow({k: row[k] for k in fieldnames})
        return output.getvalue()
