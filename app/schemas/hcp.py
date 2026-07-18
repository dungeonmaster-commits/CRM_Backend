# app/schemas/hcp.py

import uuid
from pydantic import BaseModel, ConfigDict


class HCPCreate(BaseModel):
    name: str
    specialty: str | None = None
    hospital: str | None = None
    phone: str | None = None


class HCPResponse(BaseModel):
    id: uuid.UUID
    name: str
    specialty: str | None = None
    hospital: str | None = None
    phone: str | None = None

    model_config = ConfigDict(from_attributes=True)