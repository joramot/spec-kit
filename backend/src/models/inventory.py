import uuid
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import AuditMixin


class DynamicAttributeValue(Base):
    __tablename__ = "dynamic_attribute_value"
    __table_args__ = (
        UniqueConstraint("asset_id", "definition_id", name="uq_dav_asset_definition"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    asset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("asset.id", ondelete="CASCADE"), nullable=False
    )
    definition_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("dynamic_attribute_definition.id", ondelete="CASCADE"), nullable=False
    )
    value: Mapped[str] = mapped_column(String(500), nullable=False)

    asset: Mapped["Asset"] = relationship(back_populates="dynamic_values")  # noqa: F821


class Document(Base):
    __tablename__ = "document"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    asset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("asset.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc), nullable=False
    )
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True
    )

    asset: Mapped["Asset"] = relationship(back_populates="documents")  # noqa: F821


class Repuesto(AuditMixin, Base):
    __tablename__ = "repuesto"
    __versioned__: dict = {}
    __table_args__ = (
        UniqueConstraint("organization_id", "part_number", name="uq_repuesto_org_part"),
        CheckConstraint("stock_min <= stock_max", name="ck_repuesto_stock_range"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False
    )
    part_number: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    unit: Mapped[str] = mapped_column(String(30), nullable=False)
    stock_current: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    stock_min: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    stock_max: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    unit_cost: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    bom_items: Mapped[list["BOMItem"]] = relationship(back_populates="repuesto")


class BOMItem(Base):
    __tablename__ = "bom_item"
    __table_args__ = (UniqueConstraint("asset_id", "repuesto_id", name="uq_bom_asset_repuesto"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    asset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("asset.id", ondelete="CASCADE"), nullable=False
    )
    repuesto_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("repuesto.id", ondelete="RESTRICT"), nullable=False
    )
    quantity: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(30), nullable=False)

    asset: Mapped["Asset"] = relationship(back_populates="bom_items")  # noqa: F821
    repuesto: Mapped["Repuesto"] = relationship(back_populates="bom_items")
