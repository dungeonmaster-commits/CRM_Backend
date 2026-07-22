

import uuid
from pydantic import BaseModel


class AgentChatRequest(BaseModel):
    message: str
    thread_id: str | None = None   # None = start a new conversation


class AgentResumeRequest(BaseModel):
    thread_id: str
    selected_hcp_id: uuid.UUID     # the rep's disambiguation pick


class HCPCandidate(BaseModel):
    id: str
    name: str
    specialty: str | None = None
    hospital: str | None = None


class AgentChatResponse(BaseModel):
    thread_id: str
    response_message: str
    requires_confirmation: bool
    extracted_fields: dict | None = None      # populated when a draft is ready to review
    disambiguation_candidates: list[HCPCandidate] | None = None   # populated when paused
    is_paused: bool = False