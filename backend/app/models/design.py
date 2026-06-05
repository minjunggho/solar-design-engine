"""Design ORM model."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


DESIGN_TYPES = ("max_production", "best_payback", "lowest_cost", "custom")


class Design(Base):
    __tablename__ = "designs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    design_type: Mapped[str] = mapped_column(String(32), nullable=False)
    panel_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    panel_model: Mapped[str] = mapped_column(
        String(128), nullable=False, default="Generic 400W"
    )
    panel_watt: Mapped[float] = mapped_column(Float, nullable=False, default=400.0)
    system_kw: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    annual_kwh: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    roof_segments_json: Mapped[list | dict | None] = mapped_column(JSONB, nullable=True)
    panels_json: Mapped[list | dict | None] = mapped_column(JSONB, nullable=True)
    losses_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    financials_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    inverter_recommendation: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="designs")
    reports: Mapped[list["Report"]] = relationship(
        "Report", back_populates="design", cascade="all, delete-orphan"
    )
