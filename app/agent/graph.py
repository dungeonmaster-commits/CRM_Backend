# app/agent/graph.py

from sqlalchemy.orm import Session
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.state import AgentState
from app.agent.nodes.classify_intent import classify_intent_node
from app.agent.nodes.extract_entities import extract_entities_node
from app.agent.nodes.resolve_hcp import make_resolve_hcp_node
from app.agent.nodes.log_interaction import log_interaction_node
from app.agent.nodes.edit_interaction import make_edit_interaction_node
from app.agent.nodes.get_interaction_history import make_get_interaction_history_node
from app.agent.nodes.generate_followup_suggestions import make_generate_followup_suggestions_node
from app.agent.nodes.unclear_response import unclear_response_node
from app.agent.dispatch import dispatch_by_intent

checkpointer = InMemorySaver()


def build_graph(db: Session):
    graph = StateGraph(AgentState)

    # --- nodes ---
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("extract_entities", extract_entities_node)
    graph.add_node("resolve_hcp", make_resolve_hcp_node(db))
    graph.add_node("log_interaction", log_interaction_node)
    graph.add_node("edit_interaction", make_edit_interaction_node(db))
    graph.add_node("get_interaction_history", make_get_interaction_history_node(db))
    graph.add_node("generate_followup_suggestions", make_generate_followup_suggestions_node(db))
    graph.add_node("unclear_response", unclear_response_node)

    # --- linear part: always classify, then extract, then resolve HCP ---
    graph.set_entry_point("classify_intent")
    graph.add_edge("classify_intent", "extract_entities")
    graph.add_edge("extract_entities", "resolve_hcp")

    # --- the fork: dispatch reads intent, routes to exactly one tool-node ---
    graph.add_conditional_edges(
        "resolve_hcp",
        dispatch_by_intent,
        {
            "log_interaction": "log_interaction",
            "edit_interaction": "edit_interaction",
            "get_interaction_history": "get_interaction_history",
            "generate_followup_suggestions": "generate_followup_suggestions",
            "unclear_response": "unclear_response",
        },
    )

    # --- every branch terminates the graph ---
    graph.add_edge("log_interaction", END)
    graph.add_edge("edit_interaction", END)
    graph.add_edge("get_interaction_history", END)
    graph.add_edge("generate_followup_suggestions", END)
    graph.add_edge("unclear_response", END)

    return graph.compile(checkpointer=checkpointer)