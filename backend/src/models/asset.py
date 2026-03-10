import uuid
from enum import Enum

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import AuditMixin


class AssetStatus(str, Enum):
    activo = "Activo"
    baja = "Baja/Inactivo"


class AssetLevel(str, Enum):
    plant = "plant"
    area = "area"
    equipment = "equipment"
    component = "component"


class Asset(AuditMixin, Base):
    __tablename__ = "asset"
    __versioned__: dict = {}
    __table_args__ = (
        UniqueConstraint("plant_id", "tag", name="uq_asset_plant_tag"),
        Index("ix_asset_plant_status", "plant_id", "status"),
        Index("ix_asset_parent", "parent_asset_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # tag is immutable after creation (enforced in AssetService.update())
    tag: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[AssetStatus] = mapped_column(nullable=False, default=AssetStatus.activo)
    level: Mapped[AssetLevel] = mapped_column(nullable=False)
    plant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("plant.id", ondelete="RESTRICT"), nullable=False
    )
    area_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("area.id", ondelete="SET NULL"), nullable=True
    )
    parent_asset_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("asset.id", ondelete="SET NULL"), nullable=True
    )
    family_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("asset_family.id", ondelete="SET NULL"), nullable=True
    )
    install_date: Mapped[str | None] = mapped_column(String(10), nullable=True)  # ISO date
    warranty_expiry: Mapped[str | None] = mapped_column(String(10), nullable=True)  # ISO date

    area: Mapped["Area | None"] = relationship(back_populates="assets")  # noqa: F821
    children: Mapped[list["Asset"]] = relationship(
        back_populates="parent", foreign_keys=[parent_asset_id]
    )
    parent: Mapped["Asset | None"] = relationship(
        back_populates="children", remote_side=[id], foreign_keys=[parent_asset_id]
    )
    family: Mapped["AssetFamily | None"] = relationship()  # noqa: F821
    dynamic_values: Mapped[list["DynamicAttributeValue"]] = relationship(  # noqa: F821
        back_populates="asset", cascade="all, delete-orphan"
    )
    documents: Mapped[list["Document"]] = relationship(  # noqa: F821
        back_populates="asset", cascade="all, delete-orphan"
    )
    bom_items: Mapped[list["BOMItem"]] = relationship(  # noqa: F821
        back_populates="asset", cascade="all, delete-orphan"
    )
    maintenance_plans: Mapped[list["MaintenancePlan"]] = relationship(  # noqa: F821
        back_populates="asset"
    )
