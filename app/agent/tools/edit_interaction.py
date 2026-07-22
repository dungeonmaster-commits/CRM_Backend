# app/agent/tools/edit_interaction.py

import uuid
from sqlalchemy.orm import Session

from app.services.interaction_service import InteractionService


def get_interaction_for_edit_tool(db: Session, interaction_id: uuid.UUID) -> dict | None:
    """
    Fetches the existing interaction so the agent can show current values
    alongside proposed changes. Read-only — the actual update still goes
    through PUT /api/v1/interactions/{id}, called by the rep after review.
    """
    service = InteractionService(db)
    interaction = service.repo.get(interaction_id)
    if not interaction:
        return None
    return {
        "id": str(interaction.id),
        "hcp_id": str(interaction.hcp_id),
        "sentiment": interaction.sentiment,
        "samples_given": interaction.samples_given,
        "next_steps": interaction.next_steps,
        "notes": interaction.notes,
    }