"""Project CRUD routes (scoped to the authenticated user)."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import SolarDataNotFoundError
from app.models.design import Design
from app.models.project import Project
from app.models.user import User
from app.schemas.design import DesignResponse
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.services.google_solar import GoogleSolarService

router = APIRouter(prefix="/projects", tags=["projects"])


async def _design_count(db: AsyncSession, project_id: uuid.UUID) -> int:
    result = await db.execute(
        select(func.count(Design.id)).where(Design.project_id == project_id)
    )
    return int(result.scalar() or 0)


async def _to_response(db: AsyncSession, project: Project) -> ProjectResponse:
    resp = ProjectResponse.model_validate(project)
    resp.design_count = await _design_count(db, project.id)
    return resp


async def _get_owned_project(
    db: AsyncSession, project_id: uuid.UUID, user: User
) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    if project.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your project")
    return project


@router.get("", response_model=list[ProjectResponse])
async def list_projects(
    status_filter: str | None = Query(None, alias="status"),
    skip: int = 0,
    limit: int = Query(20, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Project).where(Project.user_id == current_user.id)
    if status_filter:
        stmt = stmt.where(Project.status == status_filter)
    stmt = stmt.order_by(Project.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    projects = result.scalars().all()
    return [await _to_response(db, p) for p in projects]


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    lat, lng = 0.0, 0.0
    try:
        lat, lng = await GoogleSolarService().geocode_address(payload.address)
    except SolarDataNotFoundError:
        # Geocoding may fail without a key; project is still created at (0,0).
        pass

    project = Project(
        user_id=current_user.id,
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        address=payload.address,
        latitude=lat,
        longitude=lng,
        notes=payload.notes,
        status="draft",
    )
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return await _to_response(db, project)


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await _get_owned_project(db, project_id, current_user)
    return await _to_response(db, project)


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: uuid.UUID,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await _get_owned_project(db, project_id, current_user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return await _to_response(db, project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = await _get_owned_project(db, project_id, current_user)
    await db.delete(project)


@router.get("/{project_id}/designs", response_model=list[DesignResponse])
async def list_project_designs(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _get_owned_project(db, project_id, current_user)
    result = await db.execute(
        select(Design).where(Design.project_id == project_id).order_by(Design.created_at)
    )
    return result.scalars().all()
