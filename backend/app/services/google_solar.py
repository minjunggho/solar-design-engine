"""Google Maps Solar API + Geocoding client with Redis caching."""
from __future__ import annotations

import hashlib
import logging

import httpx

from app.core.config import settings
from app.core.security import SolarDataNotFoundError
from app.services.cache import cache_get, cache_set

logger = logging.getLogger(__name__)

DAYS = 24 * 60 * 60
SOLAR_BASE = "https://solar.googleapis.com/v1"
GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"


class GoogleSolarService:
    def __init__(self, api_key: str | None = None, geocode_key: str | None = None):
        self.api_key = api_key or settings.GOOGLE_SOLAR_API_KEY
        self.geocode_key = geocode_key or settings.GOOGLE_MAPS_API_KEY

    async def get_building_insights(self, lat: float, lng: float) -> dict:
        cache_key = f"solar:building:{lat:.6f}:{lng:.6f}"
        cached = await cache_get(cache_key)
        if cached is not None:
            return cached

        params = {
            "location.latitude": lat,
            "location.longitude": lng,
            "requiredQuality": "LOW",
            "key": self.api_key,
        }
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                f"{SOLAR_BASE}/buildingInsights:findClosest", params=params
            )

        if resp.status_code == 404:
            raise SolarDataNotFoundError(
                f"No Solar API coverage for location ({lat}, {lng})."
            )
        if resp.status_code != 200:
            raise SolarDataNotFoundError(
                f"Solar API error {resp.status_code}: {resp.text[:200]}"
            )

        data = resp.json()
        if data.get("error"):
            raise SolarDataNotFoundError(data["error"].get("message", "Solar API error"))

        quality = data.get("imageryQuality", "UNKNOWN")
        if quality == "BASE":
            logger.warning("Low imagery quality (BASE) for (%s, %s)", lat, lng)

        await cache_set(cache_key, data, 30 * DAYS)
        return data

    async def get_data_layers(
        self, lat: float, lng: float, radius_meters: int = 50
    ) -> dict:
        cache_key = f"solar:layers:{lat:.6f}:{lng:.6f}"
        cached = await cache_get(cache_key)
        if cached is not None:
            return cached

        params = {
            "location.latitude": lat,
            "location.longitude": lng,
            "radiusMeters": radius_meters,
            "view": "FULL_LAYERS",
            "requiredQuality": "LOW",
            "key": self.api_key,
        }
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(f"{SOLAR_BASE}/dataLayers:get", params=params)

        if resp.status_code != 200:
            raise SolarDataNotFoundError(
                f"Solar dataLayers error {resp.status_code}: {resp.text[:200]}"
            )

        data = resp.json()
        layers = {
            "dsm_url": data.get("dsmUrl"),
            "rgb_url": data.get("rgbUrl"),
            "annual_flux_url": data.get("annualFluxUrl"),
            "monthly_flux_url": data.get("monthlyFluxUrl"),
            "hourly_shade_urls": data.get("hourlyShadeUrls", []),
            "imagery_quality": data.get("imageryQuality"),
        }
        await cache_set(cache_key, layers, 30 * DAYS)
        return layers

    async def geocode_address(self, address: str) -> tuple[float, float]:
        addr_hash = hashlib.sha256(address.lower().strip().encode()).hexdigest()[:16]
        cache_key = f"geocode:{addr_hash}"
        cached = await cache_get(cache_key)
        if cached is not None:
            return cached["lat"], cached["lng"]

        params = {"address": address, "key": self.geocode_key}
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(GEOCODE_URL, params=params)

        data = resp.json()
        if data.get("status") != "OK" or not data.get("results"):
            raise SolarDataNotFoundError(
                f"Could not geocode address: {data.get('status', 'UNKNOWN')}"
            )

        loc = data["results"][0]["geometry"]["location"]
        lat, lng = loc["lat"], loc["lng"]
        await cache_set(cache_key, {"lat": lat, "lng": lng}, 90 * DAYS)
        return lat, lng
