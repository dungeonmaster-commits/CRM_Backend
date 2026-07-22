# app/agent/nodes/resolve_hcp.py

from sqlalchemy.orm import Session
from langgraph.types import interrupt

from app.agent.state import AgentState
from app.agent.tools.search_hcp import search_hcp_tool
from app.agent.tools.create_hcp import create_hcp_tool


def make_resolve_hcp_node(db: Session):
    def resolve_hcp_node(state: AgentState) -> dict:
        name_query = (state.get("hcp_name_raw") or "").strip()

        if not name_query:
            return {
                "hcp_id": None,
                "hcp_candidates": [],
                "response_message": "Which HCP is this about? Please include their name.",
            }

        candidates = search_hcp_tool(db, name_query)

        if len(candidates) == 0:
            # No existing match — auto-create a new HCP record and continue,
            # per the "silent create" decision. Specialty comes along for
            # free if the rep happened to mention it in the same message.
            specialty = state.get("extracted_fields", {}).get("hcp_specialty")
            new_hcp = create_hcp_tool(db, name=name_query, specialty=specialty)
            return {
                "hcp_id": new_hcp["id"],
                "hcp_candidates": [],
                "response_message": f"I didn't find '{name_query}' in the system, so I've added them as a new HCP.",
            }
        elif len(candidates) == 1:
            return {"hcp_id": candidates[0]["id"], "hcp_candidates": []}
        else:
            chosen_id = interrupt({
                "type": "hcp_disambiguation",
                "candidates": candidates,
                "message": "Multiple HCPs matched. Which one did you mean?",
            })
            return {"hcp_id": chosen_id, "hcp_candidates": []}

    return resolve_hcp_node