"""Helpers to normalize raw Google Solar API building-insights JSON."""
from __future__ import annotations

from typing import Any


def _azimuth_to_label(azimuth: float) -> str:
    dirs = [
        "North", "Northeast", "East", "Southeast",
        "South", "Southwest", "West", "Northwest",
    ]
    idx = int(((azimuth % 360) + 22.5) // 45) % 8
    return dirs[idx]


def extract_roof_segments(insights: dict) -> list[dict[str, Any]]:
    sp = insights.get("solarPotential", {})
    segments = sp.get("roofSegmentStats", [])
    result: list[dict[str, Any]] = []
    for i, seg in enumerate(segments):
        center = seg.get("center", {})
        result.append(
            {
                "segment_index": i,
                "pitch_degrees": round(seg.get("pitchDegrees", 0.0), 1),
                "azimuth_degrees": round(seg.get("azimuthDegrees", 0.0), 1),
                "azimuth_label": _azimuth_to_label(seg.get("azimuthDegrees", 0.0)),
                "panel_count": seg.get("panelsCount", 0),
                "yearly_energy_dc_kwh": round(
                    seg.get("stats", {}).get("areaMeters2", 0.0), 1
                ),
                "center_latitude": center.get("latitude"),
                "center_longitude": center.get("longitude"),
                "area_m2": round(seg.get("stats", {}).get("areaMeters2", 0.0), 1),
            }
        )
    return result


def extract_panels(insights: dict) -> list[dict[str, Any]]:
    sp = insights.get("solarPotential", {})
    panels = sp.get("solarPanels", [])
    segments = sp.get("roofSegmentStats", [])
    result: list[dict[str, Any]] = []
    for i, panel in enumerate(panels):
        center = panel.get("center", {})
        seg_idx = panel.get("segmentIndex", 0)
        azimuth = 0.0
        if 0 <= seg_idx < len(segments):
            azimuth = segments[seg_idx].get("azimuthDegrees", 0.0)
        result.append(
            {
                "panel_index": i,
                "segment_index": seg_idx,
                "latitude": center.get("latitude"),
                "longitude": center.get("longitude"),
                "orientation": panel.get("orientation", "PORTRAIT"),
                "azimuth_degrees": round(azimuth, 1),
                "yearly_energy_dc_kwh": round(panel.get("yearlyEnergyDcKwh", 0.0), 2),
            }
        )
    return result


def get_panel_capacity_watts(insights: dict) -> float:
    return float(insights.get("solarPotential", {}).get("panelCapacityWatts", 400.0))


def build_potential_response(insights: dict, lat: float, lng: float) -> dict[str, Any]:
    sp = insights.get("solarPotential", {})
    roof_segments = extract_roof_segments(insights)
    panels = extract_panels(insights)
    return {
        "building_name": insights.get("name"),
        "latitude": lat,
        "longitude": lng,
        "imagery_quality": insights.get("imageryQuality", "UNKNOWN"),
        "max_panels": sp.get("maxArrayPanelsCount", len(panels)),
        "max_array_area_m2": round(sp.get("maxArrayAreaMeters2", 0.0), 1),
        "panel_capacity_watts": get_panel_capacity_watts(insights),
        "roof_segments": roof_segments,
        "panels": panels,
        "carbon_offset_kg_per_mwh": round(sp.get("carbonOffsetFactorKgPerMwh", 386.0), 1),
        "source": "google_solar",
    }
