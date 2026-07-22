# app/agent/dispatch.py

from app.agent.state import AgentState


def dispatch_by_intent(state: AgentState) -> str:
    """
    Deterministic router — reads the already-classified intent and picks
    the next node by plain string matching. No LLM tool-calling involved;
    this is the reliability tradeoff called out in the spec, given
    gpt-oss-20b's function-calling isn't dependable enough to trust with
    autonomous tool selection over a small, closed intent set.
    """
    intent = state.get("intent", "unclear")

    routing = {
        "log": "log_interaction",
        "edit": "edit_interaction",
        "history_query": "get_interaction_history",
        "followup": "generate_followup_suggestions",
    }
    return routing.get(intent, "unclear_response")