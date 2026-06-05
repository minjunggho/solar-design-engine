"""Project Pydantic schemas."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class ProjectCreate(BaseModel):
    customer_name: str
    customer_email: EmailStr | None = None
    address: str
    notes: str | None = None


class ProjectUpdate(BaseModel):
    customer_name: str | None = None
    customer_email: EmailStr | None = None
    status: str | None = None
    notes: str | None = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_name: str
    customer_email: EmailStr | None = None
    address: str
    latitude: float
    longitude: float
    status: str
    notes: str | None = None
    design_count: int = 0
    created_at: datetime
    updated_at: datetime
