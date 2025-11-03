import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class RuleType(str, Enum):
    REGEX = "regex"
    RANGE = "range"
    CUSTOM = "custom"


class ValidationRule(Base):
    __tablename__ = "validation_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_name = Column(String(100), nullable=False, index=True)
    rule_type = Column(String(50), nullable=False, default=RuleType.CUSTOM.value)
    rule_config = Column(JSONB, nullable=False)
    error_message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

