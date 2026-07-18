# app/agent/nodes/resolve_hcp.py

from sqlalchemy.orm import Session
from langgraph.types import interrupt

from app.agent.state import AgentState
from app.agent.tools.search_hcp import search_hcp_tool


def make_resolve_hcp_node(db: Session):
    def resolve_hcp_node(state: AgentState) -> dict:
        name_query = state.get("hcp_name_raw") or ""
        candidates = search_hcp_tool(db, name_query)

        if len(candidates) == 0:
            return {
                "hcp_candidates": [],
                "response_message": "I couldn't find that HCP. Can you confirm the name?",
            }
        elif len(candidates) == 1:
            return {"hcp_id": candidates[0]["id"], "hcp_candidates": []}
        else:
            # interrupt() pauses the graph HERE. The value passed in is sent
            # back to whoever called .invoke() — it's the "question" the
            # graph is asking. Execution of this node stops at this line;
            # nothing below it runs until resume.
            chosen_id = interrupt({
                "type": "hcp_disambiguation",
                "candidates": candidates,
                "message": "Multiple HCPs matched. Which one did you mean?",
            })
            # Everything below only runs AFTER resume() is called with the rep's pick.
            return {"hcp_id": chosen_id, "hcp_candidates": []}

    return resolve_hcp_node