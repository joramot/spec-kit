"""WorkOrder model (US2 — T047)."""
import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    event,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import AuditMixin


class WorkOrderType(str, Enum):
    preventive = "preventive"
    corrective = "corrective"


class WorkOrderStatus(str, Enum):
    registered = "registered"
    in_diagnosis = "in_diagnosis"
    in_execution = "in_execution"
    completed = "completed"
    closed = "closed"
    cancelled = "cancelled"


# Allowed state machine transitions
ALLOWED_TRANSITIONS: dict[WorkOrderStatus, set[WorkOrderStatus]] = {
    WorkOrderStatus.registered: {WorkOrderStatus.in_diagnosis, WorkOrderStatus.cancelled},
    WorkOrderStatus.in_diagnosis: {WorkOrderStatus.in_execution, WorkOrderStatus.cancelled},
    WorkOrderStatus.in_execution: {WorkOrderStatus.completed, WorkOrderStatus.cancelled},
    WorkOrderStatus.completed: {WorkOrderStatus.closed},
    WorkOrderStatus.closed: set(),
    WorkOrderStatus.cancelled: set(),
}


class WorkOrder(AuditMixin, Base):
    __tablename__ = "work_order"
    __versioned__: dict = {}
    __table_args__ = (
        UniqueConstraint("plant_id", "number", name="uq_work_order_plant_number"),
        Index("ix_work_order_plant_status", "plant_id", "status"),
        Index("ix_work_order_asset_type", "asset_id", "work_order_type"),
        Index("ix_work_order_reported_at", "reported_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # auto-generated: OT-YYYY-NNNNN (set by WorkOrderService.create_corrective)
    number: Mapped[str] = mapped_column(String(50), nullable=False)
    plant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("plant.id", ondelete="RESTRICT"), nullable=False
    )
    asset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("asset.id", ondelete="RESTRICT"), nullable=False
    )
    work_order_type: Mapped[WorkOrderType] = mapped_column(nullable=False)
    status: Mapped[WorkOrderStatus] = mapped_column(
        nullable=False, default=WorkOrderStatus.registered
    )
    # priority = impact × probability (computed on save when both are set)
    priority: Mapped[int | None] = mapped_column(Integer, nullable=True)
    impact: Mapped[int | None] = mapped_column(Integer, nullable=True)
    probability: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    result_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    reported_by: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    maintenance_plan_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("maintenance_plan.id", ondelete="SET NULL"), nullable=True
    )

    asset: Mapped["Asset"] = relationship()  # noqa: F821
    plant: Mapped["Plant"] = relationship()  # noqa: F821
    maintenance_plan: Mapped["MaintenancePlan | None"] = relationship(  # noqa: F821
        back_populates="work_orders"
    )
    steps: Mapped[list["WorkOrderStep"]] = relationship(  # noqa: F821
        back_populates="work_order", cascade="all, delete-orphan", order_by="WorkOrderStep.sequence"
    )
    failure_modes: Mapped[list["FailureMode"]] = relationship(  # noqa: F821
        back_populates="work_order", cascade="all, delete-orphan"
    )
    labor_entries: Mapped[list["LaborEntry"]] = relationship(  # noqa: F821
        back_populates="work_order", cascade="all, delete-orphan"
    )
    spare_part_usages: Mapped[list["SparePartUsage"]] = relationship(  # noqa: F821
        back_populates="work_order", cascade="all, delete-orphan"
    )


@event.listens_for(WorkOrder, "before_insert")
@event.listens_for(WorkOrder, "before_update")
def compute_priority(mapper, connection, target: WorkOrder) -> None:  # noqa: ARG001
    """Auto-compute priority = impact × probability when both are set."""
    if target.impact is not None and target.probability is not None:
        target.priority = target.impact * target.probability
