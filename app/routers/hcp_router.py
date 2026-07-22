# app/routers/hcp_router.py

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_id
from app.schemas.hcp import HCPResponse, HCPCreate
from app.repositories.hcp_repository import HCPRepository

router = APIRouter(prefix="/api/v1/hcps", tags=["hcps"])


@router.get("/search", response_model=list[HCPResponse])
def search_hcps(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    _user_id=Depends(get_current_user_id),
):
    repo = HCPRepository(db)
    return repo.search_by_name(q)


@router.post("", response_model=HCPResponse, status_code=201)
def create_hcp(
    data: HCPCreate,
    db: Session = Depends(get_db),
    _user_id=Depends(get_current_user_id),
):
    from app.models.hcp import HCP
    repo = HCPRepository(db)
    hcp = HCP(name=data.name, specialty=data.specialty, hospital=data.hospital, phone=data.phone)
    return repo.create(hcp)