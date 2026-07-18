# app/models/audit_log.py

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    entity_type = Column(String, nullable=False)   # e.g. "interaction"
    entity_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    action = Column(String, nullable=False)         # "create" | "update"
    details = Column(Text, nullable=True)            # optional JSON-as-text snapshot of changes

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))