# app/routers/agent_router.py

import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from langgraph.types import Command

from app.core.database import get_db
from app.core.deps import get_current_user_id
from app.schemas.agent import AgentChatRequest, AgentResumeRequest, AgentChatResponse, HCPCandidate
from app.agent.graph import build_graph

router = APIRouter(prefix="/api/v1/agent", tags=["agent"])


def _format_response(thread_id: str, result: dict) -> AgentChatResponse:
    """
    Shared formatting logic for both /chat and /resume — translates raw
    LangGraph state (or an __interrupt__ payload) into the API's response
    shape. Kept as one function so both endpoints stay consistent.
    """
    if "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        candidates = [HCPCandidate(**c) for c in payload["candidates"]]
        return AgentChatResponse(
            thread_id=thread_id,
            response_message=payload["message"],
            requires_confirmation=False,
            disambiguation_candidates=candidates,
            is_paused=True,
        )

    return AgentChatResponse(
        thread_id=thread_id,
        response_message=result.get("response_message", ""),
        requires_confirmation=result.get("requires_confirmation", False),
        extracted_fields=result.get("extracted_fields"),
        is_paused=False,
    )


@router.post("/chat", response_model=AgentChatResponse)
def chat(
    data: AgentChatRequest,
    db: Session = Depends(get_db),
    rep_id: uuid.UUID = Depends(get_current_user_id),
):
    # A fresh thread_id per new conversation if the frontend didn't supply one
    thread_id = data.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    graph = build_graph(db)
    result = graph.invoke(
        {"user_message": data.message, "rep_id": rep_id},
        config=config,
    )
    return _format_response(thread_id, result)


@router.post("/resume", response_model=AgentChatResponse)
def resume(
    data: AgentResumeRequest,
    db: Session = Depends(get_db),
    rep_id: uuid.UUID = Depends(get_current_user_id),
):
    config = {"configurable": {"thread_id": data.thread_id}}

    graph = build_graph(db)
    result = graph.invoke(
        Command(resume=str(data.selected_hcp_id)),
        config=config,
    )
    return _format_response(data.thread_id, result)