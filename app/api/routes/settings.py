import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db
from app.repositories.field_config_repository import FieldConfigRepository
from app.schemas.field_config import (
    FieldConfigurationCreate,
    FieldConfigurationUpdate,
    FieldConfigurationResponse,
)
from app.models.field_config import FieldConfiguration

router = APIRouter()


@router.get("/fields", response_model=List[FieldConfigurationResponse])
async def list_field_configurations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[FieldConfigurationResponse]:
    repo = FieldConfigRepository(db)
    configs = await repo.get_all(skip, limit)
    return [FieldConfigurationResponse.model_validate(config) for config in configs]


@router.post("/fields", response_model=FieldConfigurationResponse)
async def create_field_configuration(
    field_data: FieldConfigurationCreate,
    db: AsyncSession = Depends(get_db),
) -> FieldConfigurationResponse:
    repo = FieldConfigRepository(db)

    existing = await repo.get_by_field_name(field_data.field_name)
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Field configuration with name '{field_data.field_name}' already exists",
        )

    field_config = FieldConfiguration(
        field_name=field_data.field_name,
        display_name=field_data.display_name,
        field_type=field_data.field_type.value,
        is_required=field_data.is_required,
        validation_rule_id=field_data.validation_rule_id,
        prompt_instruction=field_data.prompt_instruction,
    )

    created = await repo.create(field_config)
    return FieldConfigurationResponse.model_validate(created)


@router.get("/fields/{field_id}", response_model=FieldConfigurationResponse)
async def get_field_configuration(
    field_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> FieldConfigurationResponse:
    repo = FieldConfigRepository(db)
    config = await repo.get_by_id(field_id)
    if not config:
        raise HTTPException(status_code=404, detail="Field configuration not found")
    return FieldConfigurationResponse.model_validate(config)


@router.patch("/fields/{field_id}", response_model=FieldConfigurationResponse)
async def update_field_configuration(
    field_id: uuid.UUID,
    update_data: FieldConfigurationUpdate,
    db: AsyncSession = Depends(get_db),
) -> FieldConfigurationResponse:
    repo = FieldConfigRepository(db)
    config = await repo.get_by_id(field_id)
    if not config:
        raise HTTPException(status_code=404, detail="Field configuration not found")

    if update_data.display_name is not None:
        config.display_name = update_data.display_name
    if update_data.field_type is not None:
        config.field_type = update_data.field_type.value
    if update_data.is_required is not None:
        config.is_required = update_data.is_required
    if update_data.validation_rule_id is not None:
        config.validation_rule_id = update_data.validation_rule_id
    if update_data.prompt_instruction is not None:
        config.prompt_instruction = update_data.prompt_instruction

    updated = await repo.update(config)
    return FieldConfigurationResponse.model_validate(updated)


@router.delete("/fields/{field_id}")
async def delete_field_configuration(
    field_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> dict:
    repo = FieldConfigRepository(db)
    config = await repo.get_by_id(field_id)
    if not config:
        raise HTTPException(status_code=404, detail="Field configuration not found")

    await repo.delete(config)
    return {"message": "Field configuration deleted successfully"}

