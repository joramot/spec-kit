import uuid

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import AuditMixin


class Area(AuditMixin, Base):
    __tablename__ = "area"
    __versioned__: dict = {}
    __table_args__ = (UniqueConstraint("plant_id", "code", name="uq_area_plant_code"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    plant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("plant.id", ondelete="RESTRICT"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)

    plant: Mapped["Plant"] = relationship(back_populates="areas")  # noqa: F821
    assets: Mapped[list["Asset"]] = relationship(back_populates="area")  # noqa: F821
