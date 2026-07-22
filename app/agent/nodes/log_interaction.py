# app/agent/nodes/log_interaction.py

from app.agent.state import AgentState
from app.agent.tools.log_interaction import build_interaction_draft


def log_interaction_node(state: AgentState) -> dict:
    hcp_id = state.get("hcp_id")
    extracted_fields = state.get("extracted_fields", {})

    if not hcp_id:
        # Shouldn't normally happen — resolve_hcp should have set this or
        # paused on disambiguation before we ever reach this node. Defensive
        # guard in case the graph is invoked in an unexpected order later.
        return {
            "response_message": "I couldn't identify the HCP for this interaction. Could you clarify?",
            "requires_confirmation": True,
        }

    draft = build_interaction_draft(hcp_id, extracted_fields)

    return {
        "extracted_fields": draft,   # overwrite with the finalized draft shape
        "response_message": "Here's what I've got — please review and confirm before saving.",
        "requires_confirmation": True,   # stays True until the rep hits Save on the frontend
    }