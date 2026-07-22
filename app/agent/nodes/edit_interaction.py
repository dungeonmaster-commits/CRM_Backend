# app/agent/nodes/edit_interaction.py

from sqlalchemy.orm import Session

from app.agent.state import AgentState
from app.agent.tools.edit_interaction import get_interaction_for_edit_tool


def make_edit_interaction_node(db: Session):
    def edit_interaction_node(state: AgentState) -> dict:
        # In a fuller build, we'd extract the target interaction_id from the
        # message too (e.g. "edit my last visit with Dr Sharma") — for now
        # we expect it to already be in state, set by an earlier step or
        # passed in directly. Flagging this as a known simplification.
        interaction_id = state.get("extracted_fields", {}).get("interaction_id")

        if not interaction_id:
            return {
                "response_message": "Which interaction would you like to edit? Please specify.",
                "requires_confirmation": False,
            }

        existing = get_interaction_for_edit_tool(db, interaction_id)
        if not existing:
            return {
                "response_message": "I couldn't find that interaction.",
                "requires_confirmation": False,
            }

        new_fields = state.get("extracted_fields", {})
        proposed = {**existing, **{k: v for k, v in new_fields.items() if v is not None and k != "interaction_id"}}

        return {
            "extracted_fields": proposed,
            "response_message": "Here's the proposed update — please review and confirm before saving.",
            "requires_confirmation": True,
        }

    return edit_interaction_node