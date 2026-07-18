# app/repositories/hcp_repository.py

from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.hcp import HCP
from app.repositories.base import BaseRepository


class HCPRepository(BaseRepository[HCP]):
    def __init__(self, db: Session):
        super().__init__(HCP, db)

    def search_by_name(self, query: str, limit: int = 10) -> list[HCP]:
        """Used for the autocomplete endpoint — simple case-insensitive partial match."""
        return (
            self.db.query(HCP)
            .filter(HCP.name.ilike(f"%{query}%"))
            .limit(limit)
            .all()
        )