"""NREL PVWatts v8 client — fallback production estimator."""
from __future__ import annotations

import httpx

from app.core.config import settings
from app.services.cache import cache_get, cache_set

PVWATTS_URL = "https://developer.nrel.gov/api/pvwatts/v8.json"
DAYS = 24 * 60 * 60


class PVWattsService:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.NREL_API_KEY

    async def get_production(
        self,
        lat: float,
        lng: float,
        system_kw: float,
        azimuth: float = 180.0,
        tilt: float = 20.0,
        losses_pct: float = 14.0,
    ) -> dict:
        cache_key = (
            f"pvwatts:{lat:.4f}:{lng:.4f}:{system_kw:.2f}:{azimuth:.0f}:{tilt:.0f}"
        )
        cached = await cache_get(cache_key)
        if cached is not None:
            return cached

        params = {
            "api_key": self.api_key,
            "lat": lat,
            "lon": lng,
            "system_capacity": system_kw,
            "azimuth": azimuth,
            "tilt": tilt,
            "array_type": 1,  # fixed roof mount
            "module_type": 0,  # standard
            "losses": losses_pct,
            "timeframe": "monthly",
        }
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(PVWATTS_URL, params=params)

        data = resp.json()
        outputs = data.get("outputs", {})
        result = {
            "annual_kwh": round(outputs.get("ac_annual", 0.0), 1),
            "monthly_kwh": [round(v, 1) for v in outputs.get("ac_monthly", [])],
            "capacity_factor": round(outputs.get("capacity_factor", 0.0), 2),
            "source": "pvwatts",
        }
        await cache_set(cache_key, result, 7 * DAYS)
        return result
