import uuid
from enum import Enum

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class AssetCategory(str, Enum):
    rotativo = "Rotativo"
    estatico = "Estático"
    electrico = "Eléctrico"
    instrumentacion = "Instrumentación"


class AttributeDataType(str, Enum):
    text = "text"
    number = "number"
    boolean = "boolean"
    date = "date"


class AssetFamily(Base):
    __tablename__ = "asset_family"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[AssetCategory] = mapped_column(nullable=False)

    attribute_definitions: Mapped[list["DynamicAttributeDefinition"]] = relationship(
        back_populates="family", cascade="all, delete-orphan"
    )


class DynamicAttributeDefinition(Base):
    __tablename__ = "dynamic_attribute_definition"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    family_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("asset_family.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    data_type: Mapped[AttributeDataType] = mapped_column(nullable=False)
    unit: Mapped[str | None] = mapped_column(String(30), nullable=True)
    required: Mapped[bool] = mapped_column(nullable=False, default=False)

    family: Mapped["AssetFamily"] = relationship(back_populates="attribute_definitions")
