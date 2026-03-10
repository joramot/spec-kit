import uuid
from datetime import datetime, timezone
from enum import Enum

from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Role(str, Enum):
    administrator = "administrator"
    technician = "technician"
    auditor = "auditor"


class User(SQLAlchemyBaseUserTableUUID, Base):
    __tablename__ = "user"

    full_name: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    role: Mapped[Role] = mapped_column(nullable=False, default=Role.auditor)
    plant_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("plant.id", ondelete="SET NULL"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc), nullable=False
    )

    plant: Mapped["Plant | None"] = relationship(back_populates="users")  # noqa: F821
