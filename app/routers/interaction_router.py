# app/routers/interaction_router.py

import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_id
from app.schemas.interaction import InteractionCreate, InteractionUpdate, InteractionResponse
from app.services.interaction_service import InteractionService

router = APIRouter(prefix="/api/v1/interactions", tags=["interactions"])


@router.post("", response_model=InteractionResponse, status_code=201)
def create_interaction(
    data: InteractionCreate,
    db: Session = Depends(get_db),
    rep_id: uuid.UUID = Depends(get_current_user_id),
):
    service = InteractionService(db)
    return service.create_interaction(data, rep_id)


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(
    interaction_id: uuid.UUID,
    data: InteractionUpdate,
    db: Session = Depends(get_db),
    rep_id: uuid.UUID = Depends(get_current_user_id),
):
    service = InteractionService(db)
    return service.update_interaction(interaction_id, data, rep_id)


@router.get("/history/{hcp_id}", response_model=list[InteractionResponse])
def get_history(
    hcp_id: uuid.UUID,
    db: Session = Depends(get_db),
    _user_id: uuid.UUID = Depends(get_current_user_id),
):
    service = InteractionService(db)
    return service.get_history_for_hcp(hcp_id)