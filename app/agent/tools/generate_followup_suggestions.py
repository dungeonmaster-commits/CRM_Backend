# app/agent/tools/generate_followup_suggestions.py

import uuid
from sqlalchemy.orm import Session
from langchain_groq import ChatGroq

from app.core.config import settings
from app.services.interaction_service import InteractionService

llm = ChatGroq(model=settings.GROQ_MODEL, api_key=settings.GROQ_API_KEY, temperature=0.3)


def generate_followup_suggestions_tool(db: Session, hcp_id: uuid.UUID) -> str:
    service = InteractionService(db)
    history = service.get_history_for_hcp(hcp_id)

    if not history:
        return "No past interactions found — no history to base suggestions on."

    history_summary = "\n".join(
        f"- {i.interaction_date.date()}: sentiment={i.sentiment}, notes={i.notes}, next_steps={i.next_steps}"
        for i in history
    )

    prompt = f"""Based on this HCP's past interaction history, suggest 2-3 concrete follow-up
actions the sales rep should take next. Be specific and actionable.

History:
{history_summary}

Follow-up suggestions:"""

    result = llm.invoke(prompt)
    return result.content