# app/agent/nodes/get_interaction_history.py

from sqlalchemy.orm import Session

from app.agent.state import AgentState
from app.agent.tools.get_interaction_history import get_interaction_history_tool


def make_get_interaction_history_node(db: Session):
    def get_interaction_history_node(state: AgentState) -> dict:
        hcp_id = state.get("hcp_id")

        if not hcp_id:
            return {
                "response_message": "I need to know which HCP you're asking about.",
                "requires_confirmation": False,
            }

        history = get_interaction_history_tool(db, hcp_id)

        if not history:
            return {
                "response_message": "No past interactions found for this HCP.",
                "requires_confirmation": False,
            }

        summary_lines = [
            f"- {h['interaction_date'][:10]}: sentiment={h['sentiment']}, notes={h['notes']}"
            for h in history
        ]
        return {
            "response_message": "Here's the interaction history:\n" + "\n".join(summary_lines),
            "requires_confirmation": False,  # nothing to confirm — this is just a read
        }

    return get_interaction_history_node