# app/agent/tools/log_interaction.py

import uuid


def build_interaction_draft(hcp_id: uuid.UUID, extracted_fields: dict) -> dict:
    """
    Assembles a draft matching the shape of InteractionCreate — but does NOT
    call InteractionService or write to the DB. This is the hard boundary:
    the agent proposes, the rep confirms via the existing POST /interactions
    endpoint (the same one the manual form uses).
    """
    return {
        "hcp_id": str(hcp_id),
        "sentiment": extracted_fields.get("sentiment"),
        "samples_given": extracted_fields.get("samples_given", False),
        "next_steps": extracted_fields.get("next_steps"),
        "notes": extracted_fields.get("notes"),
        "products": extracted_fields.get("products", []),  # frontend resolves names -> product_ids
        "source": "ai_chat",
    }