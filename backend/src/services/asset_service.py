"""Asset service — CRUD, hierarchy, soft-deactivation, audit history."""
import uuid
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.asset import Asset, AssetStatus
from src.models.user import User


class AssetService:
    def __init__(self, db: AsyncSession, current_user: User):
        self.db = db
        self.current_user = current_user

    async def create(self, plant_id: uuid.UUID, data: dict[str, Any]) -> Asset:
        # Enforce tag uniqueness within plant
        existing = await self.db.execute(
            select(Asset).where(Asset.plant_id == plant_id, Asset.tag == data["tag"])
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Tag '{data['tag']}' already exists in this plant.",
            )
        asset = Asset(plant_id=plant_id, **data, created_by=self.current_user.id)
        self.db.add(asset)
        await self.db.flush()
        return asset

    async def get_tree(
        self, plant_id: uuid.UUID, flat: bool = False, status_filter: str | None = None
    ) -> list[Asset]:
        q = select(Asset).where(Asset.plant_id == plant_id)
        if status_filter:
            q = q.where(Asset.status == status_filter)
        q = q.options(selectinload(Asset.children))
        result = await self.db.execute(q)
        all_assets = result.scalars().all()
        if flat:
            return list(all_assets)
        # Return only root nodes; children are loaded via relationship
        return [a for a in all_assets if a.parent_asset_id is None]

    async def get_by_id(self, asset_id: uuid.UUID) -> Asset:
        result = await self.db.execute(
            select(Asset)
            .where(Asset.id == asset_id)
            .options(
                selectinload(Asset.dynamic_values),
                selectinload(Asset.documents),
                selectinload(Asset.bom_items),
                selectinload(Asset.family),
            )
        )
        asset = result.scalar_one_or_none()
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found.")
        return asset

    async def update(self, asset_id: uuid.UUID, data: dict[str, Any]) -> Asset:
        asset = await self.get_by_id(asset_id)
        # Enforce tag immutability
        if "tag" in data and data["tag"] != asset.tag:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Tag is immutable and cannot be changed after creation.",
            )
        for field, value in data.items():
            if field != "tag":
                setattr(asset, field, value)
        asset.updated_by = self.current_user.id
        await self.db.flush()
        return asset

    async def deactivate(self, asset_id: uuid.UUID, reason: str) -> Asset:
        from src.models.work_order import WorkOrder, WorkOrderStatus  # noqa: avoid circular

        asset = await self.get_by_id(asset_id)
        # Check for open work orders
        open_wos = await self.db.execute(
            select(WorkOrder).where(
                WorkOrder.asset_id == asset_id,
                WorkOrder.status.notin_(
                    [WorkOrderStatus.completed, WorkOrderStatus.closed, WorkOrderStatus.cancelled]
                ),
            )
        )
        if open_wos.scalars().first():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot deactivate asset with open work orders.",
            )
        asset.status = AssetStatus.baja
        asset.updated_by = self.current_user.id
        await self.db.flush()
        return asset

    async def get_history(self, asset_id: uuid.UUID) -> list[dict]:
        """Return Continuum version history for an asset."""
        from sqlalchemy_continuum import version_class  # noqa

        asset = await self.get_by_id(asset_id)
        AssetVersion = version_class(Asset)
        result = await self.db.execute(
            select(AssetVersion).where(AssetVersion.id == asset_id).order_by(AssetVersion.transaction_id)
        )
        versions = result.scalars().all()
        history = []
        for v in versions:
            tx = v.transaction
            history.append(
                {
                    "version": v.transaction_id,
                    "changed_at": tx.issued_at.isoformat() if tx else None,
                    "changed_by_email": tx.meta.get("user_email") if tx else None,
                    "operation": v.operation_type,
                }
            )
        return history

    async def get_qr_data(self, asset_id: uuid.UUID) -> dict:
        """Minimal data for QR/NFC scan result display."""
        from sqlalchemy import func
        from src.models.work_order import WorkOrder, WorkOrderStatus  # noqa

        asset = await self.get_by_id(asset_id)
        open_wo_count = await self.db.scalar(
            select(func.count()).where(
                WorkOrder.asset_id == asset_id,
                WorkOrder.status.notin_(
                    [WorkOrderStatus.completed, WorkOrderStatus.closed, WorkOrderStatus.cancelled]
                ),
            )
        )
        from src.models.maintenance import MaintenancePlan  # noqa

        next_pm = await self.db.scalar(
            select(MaintenancePlan.next_due_date)
            .where(MaintenancePlan.asset_id == asset_id, MaintenancePlan.active.is_(True))
            .order_by(MaintenancePlan.next_due_date)
            .limit(1)
        )
        return {
            "id": str(asset.id),
            "tag": asset.tag,
            "name": asset.name,
            "status": asset.status,
            "next_maintenance": str(next_pm) if next_pm else None,
            "open_work_orders": open_wo_count or 0,
        }
