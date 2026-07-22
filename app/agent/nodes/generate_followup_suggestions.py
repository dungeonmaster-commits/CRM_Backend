# app/agent/nodes/generate_followup_suggestions.py

from sqlalchemy.orm import Session

from app.agent.state import AgentState
from app.agent.tools.generate_followup_suggestions import generate_followup_suggestions_tool


def make_generate_followup_suggestions_node(db: Session):
    def generate_followup_suggestions_node(state: AgentState) -> dict:
        hcp_id = state.get("hcp_id")
        if not hcp_id:
            return {
                "response_message": "Which HCP would you like follow-up suggestions for?",
                "requires_confirmation": False,
            }

        suggestions = generate_followup_suggestions_tool(db, hcp_id)
        return {
            "response_message": suggestions,
            "requires_confirmation": False,
        }

    return generate_followup_suggestions_node