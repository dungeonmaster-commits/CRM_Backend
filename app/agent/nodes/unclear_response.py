# app/agent/nodes/unclear_response.py

from app.agent.state import AgentState


def unclear_response_node(state: AgentState) -> dict:
    return {
        "response_message": "I'm not sure what you'd like to do. Try: logging a visit, editing one, asking for history, or requesting follow-up suggestions.",
        "requires_confirmation": False,
    }