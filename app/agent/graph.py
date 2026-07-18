# app/agent/graph.py

from sqlalchemy.orm import Session
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.agent.state import AgentState
from app.agent.nodes.classify_intent import classify_intent_node
from app.agent.nodes.resolve_hcp import make_resolve_hcp_node

# MemorySaver for dev — in production, swap for PostgresSaver so paused
# conversations survive a server restart / work across multiple instances.
checkpointer = MemorySaver()


def build_graph(db: Session):
    graph = StateGraph(AgentState)

    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("resolve_hcp", make_resolve_hcp_node(db))

    graph.set_entry_point("classify_intent")
    graph.add_edge("classify_intent", "resolve_hcp")
    graph.add_edge("resolve_hcp", END)

    return graph.compile(checkpointer=checkpointer)