import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db
from app.repositories.log_repository import LogRepository
from app.models.system_log import LogType

router = APIRouter()


@router.get("/system")
async def get_system_logs(
    invoice_id: Optional[uuid.UUID] = Query(None),
    log_type: Optional[LogType] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    repo = LogRepository(db)
    logs = await repo.get_system_logs(invoice_id, log_type, skip, limit)
    return [
        {
            "id": str(log.id),
            "invoice_id": str(log.invoice_id) if log.invoice_id else None,
            "log_type": log.log_type,
            "message": log.message,
            "metadata": log.log_metadata,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]


@router.get("/sap")
async def get_sap_logs(
    invoice_id: Optional[uuid.UUID] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[dict]:
    repo = LogRepository(db)
    logs = await repo.get_sap_logs(invoice_id, skip, limit)
    return [
        {
            "id": str(log.id),
            "invoice_id": str(log.invoice_id),
            "request_payload": log.request_payload,
            "response_payload": log.response_payload,
            "status_code": log.status_code,
            "error_message": log.error_message,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]

