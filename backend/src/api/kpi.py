"""KPI, reports, and alerts router (US3 — T068)."""
import uuid
from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.dependencies.auth import check_plant_access, require_any_role, require_tech
from src.models.alert import AlertType
from src.services.alert_service import AlertService
from src.services.kpi_service import KPIService
from src.services.report_service import ReportService

router = APIRouter(tags=["kpi"])


# ------------------------------------------------------------------
# Reliability KPIs
# ------------------------------------------------------------------

@router.get("/plants/{plant_id}/kpi/reliability")
async def get_reliability(
    plant_id: uuid.UUID,
    date_from: date = Query(...),
    date_to: date = Query(...),
    asset_id: uuid.UUID | None = Query(None),
    current_user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    check_plant_access(current_user, plant_id)
    service = KPIService(db)
    return await service.compute_reliability(plant_id, date_from, date_to, asset_id)


# ------------------------------------------------------------------
# Dashboard summary
# ------------------------------------------------------------------

@router.get("/plants/{plant_id}/dashboard")
async def get_dashboard(
    plant_id: uuid.UUID,
    period: str = Query("month", pattern="^(week|month|quarter)$"),
    current_user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    check_plant_access(current_user, plant_id)
    service = KPIService(db)
    return await service.get_dashboard_summary(plant_id, period)


# ------------------------------------------------------------------
# Cost reports
# ------------------------------------------------------------------

@router.get("/plants/{plant_id}/reports/costs")
async def get_cost_report(
    plant_id: uuid.UUID,
    date_from: date = Query(...),
    date_to: date = Query(...),
    asset_id: uuid.UUID | None = Query(None),
    format: str = Query("json", pattern="^(json|csv)$"),
    current_user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
):
    check_plant_access(current_user, plant_id)
    service = ReportService(db)
    report = await service.generate_cost_report(plant_id, date_from, date_to, asset_id)

    if format == "csv":
        csv_content = service.format_csv(report)
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=costos-{date_from}-{date_to}.csv"},
        )
    return report


# ------------------------------------------------------------------
# Alerts
# ------------------------------------------------------------------

@router.get("/plants/{plant_id}/alerts")
async def list_alerts(
    plant_id: uuid.UUID,
    acknowledged: bool = Query(False),
    type: AlertType | None = Query(None),
    current_user=Depends(require_any_role),
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    check_plant_access(current_user, plant_id)
    service = AlertService(db)
    return await service.list_alerts(plant_id, acknowledged, type)


@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: uuid.UUID,
    current_user=Depends(require_tech),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    service = AlertService(db)
    result = await service.acknowledge(alert_id, current_user.id)
    await db.commit()
    return result
