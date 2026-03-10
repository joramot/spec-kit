"""Inventory service — Repuesto CRUD, BOM management."""
import uuid
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.inventory import BOMItem, Repuesto
from src.models.user import User


class InventoryService:
    def __init__(self, db: AsyncSession, current_user: User):
        self.db = db
        self.current_user = current_user

    # --- Repuesto ---
    async def create_repuesto(self, organization_id: uuid.UUID, data: dict[str, Any]) -> Repuesto:
        if data.get("stock_min", 0) > data.get("stock_max", 0):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="stock_min must be ≤ stock_max.",
            )
        repuesto = Repuesto(
            organization_id=organization_id, **data, created_by=self.current_user.id
        )
        self.db.add(repuesto)
        await self.db.flush()
        return repuesto

    async def get_repuesto(self, repuesto_id: uuid.UUID) -> Repuesto:
        result = await self.db.execute(select(Repuesto).where(Repuesto.id == repuesto_id))
        r = result.scalar_one_or_none()
        if not r:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repuesto not found.")
        return r

    async def update_repuesto(self, repuesto_id: uuid.UUID, data: dict[str, Any]) -> Repuesto:
        r = await self.get_repuesto(repuesto_id)
        for field, value in data.items():
            setattr(r, field, value)
        r.updated_by = self.current_user.id
        stock_min = r.stock_min
        stock_max = r.stock_max
        if stock_min > stock_max:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="stock_min must be ≤ stock_max.",
            )
        await self.db.flush()
        return r

    # --- BOM ---
    async def get_bom_for_asset(self, asset_id: uuid.UUID) -> list[BOMItem]:
        result = await self.db.execute(
            select(BOMItem)
            .where(BOMItem.asset_id == asset_id)
            .options(selectinload(BOMItem.repuesto))
        )
        return list(result.scalars().all())

    async def add_bom_item(self, asset_id: uuid.UUID, data: dict[str, Any]) -> BOMItem:
        item = BOMItem(asset_id=asset_id, **data)
        self.db.add(item)
        await self.db.flush()
        return item

    async def remove_bom_item(self, bom_item_id: uuid.UUID) -> None:
        result = await self.db.execute(select(BOMItem).where(BOMItem.id == bom_item_id))
        item = result.scalar_one_or_none()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="BOM item not found.")
        await self.db.delete(item)

    def is_stock_low(self, repuesto: Repuesto) -> bool:
        return repuesto.stock_current <= repuesto.stock_min
