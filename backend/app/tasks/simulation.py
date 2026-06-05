"""Background simulation tasks (PVWatts fallback runs off the request path)."""
from __future__ import annotations

import asyncio

from app.services.pvwatts import PVWattsService
from app.tasks.celery_app import celery_app


@celery_app.task(name="simulation.pvwatts_production")
def pvwatts_production(lat: float, lng: float, system_kw: float,
                      azimuth: float = 180.0, tilt: float = 20.0) -> dict:
    """Run a PVWatts estimate in the background and return the result dict."""
    return asyncio.run(
        PVWattsService().get_production(lat, lng, system_kw, azimuth, tilt)
    )
