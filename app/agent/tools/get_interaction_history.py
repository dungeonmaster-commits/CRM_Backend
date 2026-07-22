# app/agent/tools/get_interaction_history.py

import uuid
from sqlalchemy.orm import Session

from app.services.interaction_service import InteractionService


def get_interaction_history_tool(db: Session, hcp_id: uuid.UUID) -> list[dict]:
    """
    Thin wrapper around InteractionService — the same service the
    GET /api/v1/interactions/history/{hcp_id} endpoint uses. Read-only,
    so no draft/confirmation step needed, unlike log_interaction.
    """
    service = InteractionService(db)
    interactions = service.get_history_for_hcp(hcp_id)
    return [
        {
            "id": str(i.id),
            "interaction_date": i.interaction_date.isoformat(),
            "sentiment": i.sentiment,
            "samples_given": i.samples_given,
            "next_steps": i.next_steps,
            "notes": i.notes,
            "source": i.source,
        }
        for i in interactions
    ]