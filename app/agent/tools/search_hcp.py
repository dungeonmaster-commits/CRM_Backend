# app/agent/tools/search_hcp.py

from sqlalchemy.orm import Session
from app.repositories.hcp_repository import HCPRepository


def search_hcp_tool(db: Session, name_query: str) -> list[dict]:
    """
    Thin wrapper around HCPRepository — the same repository the
    GET /api/v1/hcps/search endpoint uses. No duplicated logic.
    """
    repo = HCPRepository(db)
    hcps = repo.search_by_name(name_query)
    return [
        {"id": str(h.id), "name": h.name, "specialty": h.specialty, "hospital": h.hospital}
        for h in hcps
    ]