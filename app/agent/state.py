# app/agent/state.py

from typing import TypedDict, Optional
import uuid


class AgentState(TypedDict, total=False):
    # --- raw input ---
    user_message: str
    rep_id: uuid.UUID

    # --- classification ---
    intent: str                    # "log" | "edit" | "history_query" | "followup" | "unclear"

    # --- entity extraction (from natural language) ---
    hcp_name_raw: str | None
    extracted_fields: dict         # products, sentiment, samples_given, next_steps, notes, interaction_date

    # --- HCP resolution ---
    hcp_id: uuid.UUID | None
    hcp_candidates: list[dict]     # populated when disambiguation is needed

    # --- output ---
    response_message: str
    requires_confirmation: bool    # True until the human explicitly saves via POST /interactions