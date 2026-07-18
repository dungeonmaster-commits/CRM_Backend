import uuid
from sqlalchemy.orm import Session
from app.models.interaction import Interaction
from app.models.interaction_product import InteractionProduct
from app.repositories.base import BaseRepository


class InteractionRepository(BaseRepository[Interaction]):
    def __init__(self, db: Session):
        super().__init__(Interaction, db)

    def get_history_for_hcp(self, hcp_id: uuid.UUID) -> list[Interaction]:
        return (
            self.db.query(Interaction)
            .filter(Interaction.hcp_id == hcp_id)
            .order_by(Interaction.interaction_date.desc())
            .all()
        )

    def add_products(self, interaction_id: uuid.UUID, product_ids: list[uuid.UUID]) -> None:
        for pid in product_ids:
            self.db.add(InteractionProduct(interaction_id=interaction_id, product_id=pid))
        self.db.commit()

    def clear_products(self, interaction_id: uuid.UUID) -> None:
        self.db.query(InteractionProduct).filter(
            InteractionProduct.interaction_id == interaction_id
        ).delete()
        self.db.commit()