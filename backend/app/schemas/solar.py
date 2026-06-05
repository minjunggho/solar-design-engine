"""Solar analysis Pydantic schemas."""
from __future__ import annotations

from pydantic import BaseModel


class SolarPotentialRequest(BaseModel):
    address: str


class RoofSegment(BaseModel):
    segment_index: int
    pitch_degrees: float
    azimuth_degrees: float
    panel_count: int
    yearly_energy_dc_kwh: float
    center_latitude: float | None = None
    center_longitude: float | None = None


class SolarPanel(BaseModel):
    segment_index: int
    latitude: float
    longitude: float
    orientation: str
    yearly_energy_dc_kwh: float


class SolarPotentialResponse(BaseModel):
    building_name: str | None = None
    latitude: float
    longitude: float
    imagery_quality: str
    max_panels: int
    max_array_area_m2: float
    panel_capacity_watts: float
    roof_segments: list[RoofSegment]
    panels: list[SolarPanel]
    carbon_offset_kg_per_mwh: float
    source: str = "google_solar"


class ProposalGenerateRequest(BaseModel):
    design_id: str
    company_logo_url: str | None = None
