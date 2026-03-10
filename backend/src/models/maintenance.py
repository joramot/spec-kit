"""MaintenancePlan model (US2 — T046)."""
import uuid
from datetime import date
from enum import Enum

from sqlalchemy import Boolean, CheckConstraint, Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import AuditMixin


class TriggerType(str, Enum):
    time = "time"
    usage = "usage"
    condition = "condition"


class MaintenancePlan(AuditMixin, Base):
    __tablename__ = "maintenance_plan"
    __versioned__: dict = {}
    __table_args__ = (
        CheckConstraint(
            "(trigger_type = 'time' AND trigger_interval_days IS NOT NULL) OR "
            "(trigger_type = 'usage' AND trigger_interval_hours IS NOT NULL) OR "
            "(trigger_type = 'condition' AND condition_description IS NOT NULL)",
            name="ck_maintenance_plan_trigger_field",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    asset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("asset.id", ondelete="RESTRICT"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    trigger_type: Mapped[TriggerType] = mapped_column(nullable=False)
    trigger_interval_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    trigger_interval_hours: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    condition_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    next_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    asset: Mapped["Asset"] = relationship(back_populates="maintenance_plans")  # noqa: F821
    work_orders: Mapped[list["WorkOrder"]] = relationship(  # noqa: F821
        back_populates="maintenance_plan"
    )
