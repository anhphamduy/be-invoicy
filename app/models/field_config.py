import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class FieldType(str, Enum):
    TEXT = "text"
    NUMBER = "number"
    DATE = "date"
    CURRENCY = "currency"


class FieldConfiguration(Base):
    __tablename__ = "field_configurations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(200), nullable=False)
    field_type = Column(String(50), nullable=False, default=FieldType.TEXT.value)
    is_required = Column(Boolean, default=False, nullable=False)
    validation_rule_id = Column(UUID(as_uuid=True), ForeignKey("validation_rules.id"), nullable=True)
    prompt_instruction = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

