# app/schemas/interaction.py

import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class InteractionCreate(BaseModel):
    hcp_id: uuid.UUID
    interaction_date: datetime
    sentiment: str | None = None
    samples_given: bool = False
    next_steps: str | None = None
    notes: str | None = None
    source: str = "form"          # "form" | "ai_chat" — set by whichever path calls this
    product_ids: list[uuid.UUID] = []


class InteractionUpdate(BaseModel):
    interaction_date: datetime | None = None
    sentiment: str | None = None
    samples_given: bool | None = None
    next_steps: str | None = None
    notes: str | None = None
    product_ids: list[uuid.UUID] | None = None


class InteractionResponse(BaseModel):
    id: uuid.UUID
    hcp_id: uuid.UUID
    rep_id: uuid.UUID
    interaction_date: datetime
    sentiment: str | None = None
    samples_given: bool
    next_steps: str | None = None
    notes: str | None = None
    source: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)