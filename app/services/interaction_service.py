# app/services/interaction_service.py

import uuid
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.interaction_repository import InteractionRepository
from app.repositories.hcp_repository import HCPRepository
from app.repositories.audit_log_repository import AuditLogRepository
from app.models.interaction import Interaction
from app.models.audit_log import AuditLog
from app.schemas.interaction import InteractionCreate, InteractionUpdate


class InteractionService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = InteractionRepository(db)
        self.hcp_repo = HCPRepository(db)
        self.audit_repo = AuditLogRepository(db)

    def create_interaction(self, data: InteractionCreate, rep_id: uuid.UUID) -> Interaction:
        # Validate the HCP actually exists before writing anything
        hcp = self.hcp_repo.get(data.hcp_id)
        if not hcp:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="HCP not found.")

        interaction = Interaction(
            hcp_id=data.hcp_id,
            rep_id=rep_id,
            interaction_date=data.interaction_date,
            sentiment=data.sentiment,
            samples_given=data.samples_given,
            next_steps=data.next_steps,
            notes=data.notes,
            source=data.source,
        )
        interaction = self.repo.create(interaction)

        if data.product_ids:
            self.repo.add_products(interaction.id, data.product_ids)

        self.audit_repo.create(
            AuditLog(
                user_id=rep_id,
                entity_type="interaction",
                entity_id=interaction.id,
                action="create",
                details=f"source={data.source}",
            )
        )
        return interaction

    def update_interaction(
        self, interaction_id: uuid.UUID, data: InteractionUpdate, rep_id: uuid.UUID
    ) -> Interaction:
        interaction = self.repo.get(interaction_id)
        if not interaction:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interaction not found.")

        update_fields = data.model_dump(exclude_unset=True, exclude={"product_ids"})
        for key, value in update_fields.items():
            setattr(interaction, key, value)
        self.db.commit()
        self.db.refresh(interaction)

        if data.product_ids is not None:
            self.repo.clear_products(interaction.id)
            self.repo.add_products(interaction.id, data.product_ids)

        self.audit_repo.create(
            AuditLog(
                user_id=rep_id,
                entity_type="interaction",
                entity_id=interaction.id,
                action="update",
                details=str(update_fields),
            )
        )
        return interaction

    def get_history_for_hcp(self, hcp_id: uuid.UUID) -> list[Interaction]:
        return self.repo.get_history_for_hcp(hcp_id)