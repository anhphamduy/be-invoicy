import uuid
from typing import Optional, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.field_config import FieldConfiguration


class FieldConfigRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, field_config: FieldConfiguration) -> FieldConfiguration:
        self.session.add(field_config)
        await self.session.commit()
        await self.session.refresh(field_config)
        return field_config

    async def get_by_id(self, field_id: uuid.UUID) -> Optional[FieldConfiguration]:
        result = await self.session.execute(
            select(FieldConfiguration).where(FieldConfiguration.id == field_id)
        )
        return result.scalar_one_or_none()

    async def get_by_field_name(self, field_name: str) -> Optional[FieldConfiguration]:
        result = await self.session.execute(
            select(FieldConfiguration).where(FieldConfiguration.field_name == field_name)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[FieldConfiguration]:
        result = await self.session.execute(
            select(FieldConfiguration)
            .order_by(FieldConfiguration.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update(self, field_config: FieldConfiguration) -> FieldConfiguration:
        await self.session.commit()
        await self.session.refresh(field_config)
        return field_config

    async def delete(self, field_config: FieldConfiguration) -> None:
        await self.session.delete(field_config)
        await self.session.commit()


