import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.field_config import FieldType


class FieldConfigurationBase(BaseModel):
    field_name: str
    display_name: str
    field_type: FieldType = FieldType.TEXT
    is_required: bool = False
    prompt_instruction: Optional[str] = None


class FieldConfigurationCreate(FieldConfigurationBase):
    validation_rule_id: Optional[uuid.UUID] = None


class FieldConfigurationUpdate(BaseModel):
    display_name: Optional[str] = None
    field_type: Optional[FieldType] = None
    is_required: Optional[bool] = None
    validation_rule_id: Optional[uuid.UUID] = None
    prompt_instruction: Optional[str] = None


class FieldConfigurationResponse(FieldConfigurationBase):
    id: uuid.UUID
    validation_rule_id: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

