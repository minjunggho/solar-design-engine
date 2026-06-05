"""Proposal PDF generation + download routes."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.design import Design
from app.models.project import Project
from app.models.report import Report
from app.models.user import User
from app.schemas.solar import ProposalGenerateRequest
from app.services.proposal import generate_proposal_pdf

router = APIRouter(prefix="/proposals", tags=["proposals"])


@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate(
    payload: ProposalGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    design = (
        await db.execute(select(Design).where(Design.id == uuid.UUID(payload.design_id)))
    ).scalar_one_or_none()
    if design is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Design not found")

    project = (
        await db.execute(select(Project).where(Project.id == design.project_id))
    ).scalar_one_or_none()
    if project is None or project.user_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your design")

    pdf_bytes = generate_proposal_pdf(
        customer_name=project.customer_name,
        address=project.address,
        company_name=current_user.company_name,
        design={
            "panel_count": design.panel_count,
            "panel_watt": design.panel_watt,
            "panel_model": design.panel_model,
            "system_kw": design.system_kw,
            "annual_kwh": design.annual_kwh,
            "inverter_recommendation": design.inverter_recommendation,
            "losses_json": design.losses_json,
            "financials_json": design.financials_json,
        },
    )

    report = Report(
        design_id=design.id,
        project_id=project.id,
        pdf_data=pdf_bytes,
    )
    db.add(report)
    project.status = "proposal_sent"
    await db.flush()
    await db.refresh(report)

    return {
        "report_id": str(report.id),
        "pdf_url": f"/api/v1/proposals/{report.id}/pdf",
    }


@router.get("/{report_id}/pdf")
async def download_pdf(
    report_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    report = (
        await db.execute(select(Report).where(Report.id == report_id))
    ).scalar_one_or_none()
    if report is None or report.pdf_data is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Report not found")

    project = (
        await db.execute(select(Project).where(Project.id == report.project_id))
    ).scalar_one_or_none()
    if project is None or project.user_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your report")

    return Response(
        content=report.pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="solar_proposal.pdf"'
        },
    )
