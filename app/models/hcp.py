import uuid
from sqlalchemy import Column,String
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class HCP(Base):
    __tablename__="hcps"

    id=Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name=Column(String,nullable=False,index=True)
    specialty=Column(String,nullable=True)
    hospital=Column(String,nullable=True)
    phone=Column(String,nullable=True)


    