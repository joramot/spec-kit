import uuid

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import AuditMixin


class Plant(AuditMixin, Base):
    __tablename__ = "plant"
    __versioned__: dict = {}
    __table_args__ = (UniqueConstraint("organization_id", "code", name="uq_plant_org_code"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)

    organization: Mapped["Organization"] = relationship(back_populates="plants")  # noqa: F821
    areas: Mapped[list["Area"]] = relationship(back_populates="plant")  # noqa: F821
    users: Mapped[list["User"]] = relationship(back_populates="plant")  # noqa: F821
