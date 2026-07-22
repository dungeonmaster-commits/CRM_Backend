# app/agent/tools/create_hcp.py

from sqlalchemy.orm import Session

from app.models.hcp import HCP
from app.repositories.hcp_repository import HCPRepository


def create_hcp_tool(db: Session, name: str, specialty: str | None = None) -> dict:
    """
    Creates a new HCP record. Unlike log_interaction, this IS a direct write —
    but it's creating supporting reference data (an HCP profile), not the
    interaction record itself. The spec's hard "no direct write" rule is
    specifically about interactions; the human still confirms the actual
    interaction via the form's Save button afterward.
    """
    repo = HCPRepository(db)
    hcp = HCP(name=name, specialty=specialty)
    hcp = repo.create(hcp)
    return {"id": str(hcp.id), "name": hcp.name, "specialty": hcp.specialty, "hospital": hcp.hospital}