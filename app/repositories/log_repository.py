import uuid
from typing import List, Optional
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system_log import SystemLog, LogType
from app.models.sap_log import SapLog


class LogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_system_log(
        self,
        log_type: LogType,
        message: str,
        invoice_id: Optional[uuid.UUID] = None,
        metadata: Optional[dict] = None,
    ) -> SystemLog:
        log = SystemLog(
            invoice_id=invoice_id,
            log_type=log_type.value,
            message=message,
            log_metadata=metadata,
        )
        self.session.add(log)
        await self.session.commit()
        await self.session.refresh(log)
        return log

    async def get_system_logs(
        self,
        invoice_id: Optional[uuid.UUID] = None,
        log_type: Optional[LogType] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[SystemLog]:
        query = select(SystemLog)
        if invoice_id:
            query = query.where(SystemLog.invoice_id == invoice_id)
        if log_type:
            query = query.where(SystemLog.log_type == log_type.value)

        result = await self.session.execute(
            query.order_by(SystemLog.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create_sap_log(
        self,
        invoice_id: uuid.UUID,
        request_payload: dict,
        response_payload: Optional[dict] = None,
        status_code: Optional[int] = None,
        error_message: Optional[str] = None,
    ) -> SapLog:
        log = SapLog(
            invoice_id=invoice_id,
            request_payload=request_payload,
            response_payload=response_payload,
            status_code=status_code,
            error_message=error_message,
        )
        self.session.add(log)
        await self.session.commit()
        await self.session.refresh(log)
        return log

    async def get_sap_logs(
        self,
        invoice_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[SapLog]:
        query = select(SapLog)
        if invoice_id:
            query = query.where(SapLog.invoice_id == invoice_id)

        result = await self.session.execute(
            query.order_by(SapLog.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

