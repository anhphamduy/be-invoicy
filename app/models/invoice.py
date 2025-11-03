import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class InvoiceStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    EXTRACTED = "extracted"
    VALIDATED = "validated"
    FLAGGED = "flagged"
    INTEGRATED = "integrated"


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    file_path = Column(Text, nullable=False)
    extracted_data = Column(JSONB, nullable=True)
    status = Column(String(50), nullable=False, default=InvoiceStatus.PENDING.value, index=True)
    confidence_scores = Column(JSONB, nullable=True)
    validation_errors = Column(JSONB, nullable=True)
    sap_integration_status = Column(String(50), nullable=True)
    sap_response = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

