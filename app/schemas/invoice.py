import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from app.models.invoice import InvoiceStatus


class InvoiceBase(BaseModel):
    file_path: str
    status: InvoiceStatus = InvoiceStatus.PENDING


class InvoiceCreate(InvoiceBase):
    user_id: uuid.UUID


class InvoiceUpdate(BaseModel):
    extracted_data: Optional[dict[str, Any]] = None
    status: Optional[InvoiceStatus] = None
    confidence_scores: Optional[dict[str, float]] = None
    validation_errors: Optional[dict[str, str]] = None
    sap_integration_status: Optional[str] = None
    sap_response: Optional[dict[str, Any]] = None


class InvoiceResponse(InvoiceBase):
    id: uuid.UUID
    user_id: uuid.UUID
    extracted_data: Optional[dict[str, Any]] = None
    confidence_scores: Optional[dict[str, float]] = None
    validation_errors: Optional[dict[str, str]] = None
    sap_integration_status: Optional[str] = None
    sap_response: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

