"""Asset families and dynamic attribute definitions router."""
import uuid

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.database import get_db
from src.dependencies.auth import require_admin, require_any_role
from src.models.asset_family import AssetFamily, DynamicAttributeDefinition

router = APIRouter(prefix="/asset-families", tags=["asset-families"])


class FamilyCreate(BaseModel):
    name: str
    category: str


class AttributeCreate(BaseModel):
    name: str
    data_type: str
    unit: str | None = None
    required: bool = False


@router.get("", dependencies=[Depends(require_any_role)])
async def list_families(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AssetFamily).options(selectinload(AssetFamily.attribute_definitions))
    )
    return result.scalars().all()


@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
async def create_family(body: FamilyCreate, db: AsyncSession = Depends(get_db)):
    family = AssetFamily(**body.model_dump())
    db.add(family)
    await db.flush()
    return family


@router.post(
    "/{family_id}/attributes",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def add_attribute(
    family_id: uuid.UUID, body: AttributeCreate, db: AsyncSession = Depends(get_db)
):
    attr = DynamicAttributeDefinition(family_id=family_id, **body.model_dump())
    db.add(attr)
    await db.flush()
    return attr


@router.delete(
    "/{family_id}/attributes/{attr_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_attribute(
    family_id: uuid.UUID, attr_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(DynamicAttributeDefinition).where(
            DynamicAttributeDefinition.id == attr_id,
            DynamicAttributeDefinition.family_id == family_id,
        )
    )
    attr = result.scalar_one_or_none()
    if attr:
        await db.delete(attr)
