"""AlertEvent model (US3 — T061)."""
import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class AlertType(str, Enum):
    warranty_expiry = "warranty_expiry"
    maintenance_due = "maintenance_due"
    stock_low = "stock_low"


class AlertEntityType(str, Enum):
    asset = "asset"
    repuesto = "repuesto"
    maintenance_plan = "maintenance_plan"


class AlertEvent(Base):
    __tablename__ = "alert_event"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    alert_type: Mapped[AlertType] = mapped_column(nullable=False)
    entity_type: Mapped[AlertEntityType] = mapped_column(nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    plant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("plant.id", ondelete="RESTRICT"), nullable=False
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    acknowledged_by: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("user.id", ondelete="SET NULL"), nullable=True
    )
    email_sent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    email_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
