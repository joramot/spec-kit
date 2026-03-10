"""Assets API router — per contracts/assets-api.md."""
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth import current_active_user
from src.core.database import get_db
from src.dependencies.auth import require_admin, require_any_role
from src.models.user import User
from src.services.asset_service import AssetService

router = APIRouter(prefix="/plants/{plant_id}/assets", tags=["assets"])
asset_router = APIRouter(prefix="/assets", tags=["assets"])


class AssetCreate(BaseModel):
    tag: str
    name: str
    category: str
    level: str
    area_id: uuid.UUID | None = None
    parent_asset_id: uuid.UUID | None = None
    family_id: uuid.UUID | None = None
    install_date: str | None = None
    warranty_expiry: str | None = None


class AssetUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    area_id: uuid.UUID | None = None
    parent_asset_id: uuid.UUID | None = None
    family_id: uuid.UUID | None = None
    install_date: str | None = None
    warranty_expiry: str | None = None


class DeactivateRequest(BaseModel):
    reason: str


@router.get("", dependencies=[Depends(require_any_role)])
async def list_assets(
    plant_id: uuid.UUID,
    flat: bool = False,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    _check_plant_access(current_user, plant_id)
    svc = AssetService(db, current_user)
    return await svc.get_tree(plant_id, flat=flat, status_filter=status)


@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
async def create_asset(
    plant_id: uuid.UUID,
    body: AssetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    _check_plant_access(current_user, plant_id)
    svc = AssetService(db, current_user)
    return await svc.create(plant_id, body.model_dump(exclude_none=True))


@asset_router.get("/{asset_id}", dependencies=[Depends(require_any_role)])
async def get_asset(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    svc = AssetService(db, current_user)
    return await svc.get_by_id(asset_id)


@asset_router.patch("/{asset_id}", dependencies=[Depends(require_admin)])
async def update_asset(
    asset_id: uuid.UUID,
    body: AssetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    svc = AssetService(db, current_user)
    return await svc.update(asset_id, body.model_dump(exclude_none=True))


@asset_router.post("/{asset_id}/deactivate", dependencies=[Depends(require_admin)])
async def deactivate_asset(
    asset_id: uuid.UUID,
    body: DeactivateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    svc = AssetService(db, current_user)
    return await svc.deactivate(asset_id, body.reason)


@asset_router.get("/{asset_id}/history", dependencies=[Depends(require_any_role)])
async def get_asset_history(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    from src.models.user import Role  # noqa
    if current_user.role == Role.technician:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Technicians cannot access audit history.",
        )
    svc = AssetService(db, current_user)
    return await svc.get_history(asset_id)


@asset_router.get("/{asset_id}/qr-data", dependencies=[Depends(require_any_role)])
async def get_qr_data(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(current_active_user),
):
    svc = AssetService(db, current_user)
    return await svc.get_qr_data(asset_id)


def _check_plant_access(user: User, plant_id: uuid.UUID) -> None:
    """Enforce HTTP 403 for plant-scoped users accessing other plants."""
    if user.plant_id is not None and user.plant_id != plant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to this plant is not permitted for your account.",
        )
