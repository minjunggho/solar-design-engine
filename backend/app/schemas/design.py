"""Design Pydantic schemas."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class DesignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    design_type: str
    panel_count: int
    panel_model: str
    panel_watt: float
    system_kw: float
    annual_kwh: float
    losses_json: dict[str, Any] | None = None
    financials_json: dict[str, Any] | None = None
    panels_json: list[dict[str, Any]] | None = None
    roof_segments_json: list[dict[str, Any]] | None = None
    inverter_recommendation: str | None = None
    is_active: bool
    created_at: datetime


class AutoDesignRequest(BaseModel):
    project_id: uuid.UUID
    monthly_bill: float = Field(default=0.0, ge=0)
    electricity_rate: float = Field(default=0.15, gt=0)
    system_cost_per_watt: float = Field(default=3.5, gt=0)


class AutoDesignResponse(BaseModel):
    designs: list[DesignResponse]
    roof_segments: list[dict[str, Any]]
    panels: list[dict[str, Any]]


class SelectDesignRequest(BaseModel):
    design_id: uuid.UUID
