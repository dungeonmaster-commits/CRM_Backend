# app/agent/tools/extract_entities.py

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq

from app.core.config import settings


class ExtractedInteraction(BaseModel):
    hcp_name: str = Field(description="The name of the doctor/HCP mentioned, as written by the rep")
    hcp_specialty: str | None = Field(
        default=None, description="The HCP's medical specialty, ONLY if explicitly mentioned (e.g. 'neurosurgeon', 'cardiologist')"
    )
    products: list[str] | None = Field(default=None, description="Product/drug names discussed, if any")
    sentiment: str | None = Field(default=None, description="positive, neutral, or negative")
    samples_given: bool = Field(default=False, description="Whether samples were given to the HCP")
    next_steps: str | None = Field(default=None, description="Any follow-up action mentioned")
    notes: str | None = Field(default=None, description="Any other relevant free-text detail")


llm = ChatGroq(model=settings.GROQ_MODEL, api_key=settings.GROQ_API_KEY, temperature=0)
structured_llm = llm.with_structured_output(ExtractedInteraction)


def extract_entities_tool(message: str) -> ExtractedInteraction:
    result = structured_llm.invoke(
        f"Extract structured interaction details from this rep's message:\n\n{message}"
    )
    if result.products is None:
        result.products = []
    return result