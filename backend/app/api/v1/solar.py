"""Solar analysis + auto-design routes."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import SolarDataNotFoundError
from app.models.design import Design
from app.models.project import Project
from app.models.user import User
from app.schemas.design import (
    AutoDesignRequest,
    AutoDesignResponse,
    DesignResponse,
    SelectDesignRequest,
)
from app.schemas.solar import SolarPotentialRequest, SolarPotentialResponse
from app.services.auto_design import AutoDesignService
from app.services.google_solar import GoogleSolarService
from app.services.solar_parser import build_potential_response

router = APIRouter(prefix="/solar", tags=["solar"])


async def _owned_project(db: AsyncSession, project_id: uuid.UUID, user: User) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    if project.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your project")
    return project


@router.post("/analyze", response_model=SolarPotentialResponse)
async def analyze(
    payload: SolarPotentialRequest,
    current_user: User = Depends(get_current_user),
):
    service = GoogleSolarService()
    try:
        lat, lng = await service.geocode_address(payload.address)
        insights = await service.get_building_insights(lat, lng)
    except SolarDataNotFoundError as exc:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=(
                f"{exc} Solar API has no coverage here. You can proceed with a "
                "NREL/PVWatts estimate or draw the roof manually (roadmap)."
            ),
        )
    return build_potential_response(insights, lat, lng)


@router.post("/auto-design", response_model=AutoDesignResponse)
async def auto_design(
    payload: AutoDesignRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await _owned_project(db, payload.project_id, current_user)
    service = GoogleSolarService()
    try:
        if project.latitude or project.longitude:
            lat, lng = project.latitude, project.longitude
        else:
            lat, lng = await service.geocode_address(project.address)
            project.latitude, project.longitude = lat, lng
        insights = await service.get_building_insights(lat, lng)
    except SolarDataNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(exc))

    result = AutoDesignService().generate_designs(
        insights,
        monthly_bill=payload.monthly_bill,
        electricity_rate=payload.electricity_rate,
        system_cost_per_watt=payload.system_cost_per_watt,
    )
    if not result["designs"]:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "No usable roof area found for this building.",
        )

    # Replace any previously generated auto-designs for this project.
    await db.execute(
        Design.__table__.delete().where(Design.project_id == project.id)
    )

    created: list[Design] = []
    for d in result["designs"]:
        design = Design(project_id=project.id, **d)
        db.add(design)
        created.append(design)

    project.status = "designed"
    await db.flush()
    for design in created:
        await db.refresh(design)

    return AutoDesignResponse(
        designs=[DesignResponse.model_validate(d) for d in created],
        roof_segments=result["roof_segments"],
        panels=result["panels"],
    )


@router.post("/select-design", response_model=DesignResponse)
async def select_design(
    payload: SelectDesignRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Design).where(Design.id == payload.design_id))
    design = result.scalar_one_or_none()
    if design is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Design not found")
    await _owned_project(db, design.project_id, current_user)

    # Deactivate siblings, activate this one.
    await db.execute(
        update(Design)
        .where(Design.project_id == design.project_id)
        .values(is_active=False)
    )
    design.is_active = True
    db.add(design)
    await db.flush()
    await db.refresh(design)
    return design
