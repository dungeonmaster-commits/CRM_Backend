# app/agent/nodes/extract_entities.py

from app.agent.state import AgentState
from app.agent.tools.extract_entities import extract_entities_tool


def extract_entities_node(state: AgentState) -> dict:
    message = state["user_message"]
    extracted = extract_entities_tool(message)

    return {
        "hcp_name_raw": extracted.hcp_name,
        "extracted_fields": {
            "hcp_specialty": extracted.hcp_specialty,
            "products": extracted.products,
            "sentiment": extracted.sentiment,
            "samples_given": extracted.samples_given,
            "next_steps": extracted.next_steps,
            "notes": extracted.notes,
        },
    }