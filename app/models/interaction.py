
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hcp_id = Column(UUID(as_uuid=True), ForeignKey("hcps.id"), nullable=False, index=True)
    rep_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)

    interaction_date = Column(DateTime(timezone=True), nullable=False, index=True)
    sentiment = Column(String, nullable=True)       # e.g. "positive" | "neutral" | "negative"
    samples_given = Column(Boolean, default=False)
    next_steps = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    source = Column(String, nullable=False, default="form")  # "form" | "ai_chat"

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    products = relationship("InteractionProduct", back_populates="interaction", cascade="all, delete-orphan")