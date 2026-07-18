# app/agent/nodes/classify_intent.py

from langchain_groq import ChatGroq
from app.core.config import settings
from app.agent.state import AgentState

llm = ChatGroq(model=settings.GROQ_MODEL, api_key=settings.GROQ_API_KEY, temperature=0)

INTENT_PROMPT = """You are an intent classifier for a pharma CRM assistant.
Classify the user's message into exactly one of these intents:
- log: the rep wants to log a new HCP interaction
- edit: the rep wants to edit/correct a previously logged interaction
- history_query: the rep wants to see past interactions for an HCP
- followup: the rep wants AI-suggested follow-up actions for an HCP
- unclear: none of the above fit, or the message is ambiguous

Respond with ONLY the single word intent, nothing else.

User message: {message}"""


def classify_intent_node(state: AgentState) -> dict:
    message = state["user_message"]
    prompt = INTENT_PROMPT.format(message=message)
    result = llm.invoke(prompt)
    intent = result.content.strip().lower()

    valid_intents = {"log", "edit", "history_query", "followup", "unclear"}
    if intent not in valid_intents:
        intent = "unclear"

    return {"intent": intent}