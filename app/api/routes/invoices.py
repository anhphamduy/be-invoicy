import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db
from app.repositories.invoice_repository import InvoiceRepository
from app.services.invoice_service import InvoiceService
from app.schemas.invoice import InvoiceResponse, InvoiceUpdate

router = APIRouter()


@router.get("/", response_model=List[InvoiceResponse])
async def list_invoices(
    user_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> List[InvoiceResponse]:
    invoice_repo = InvoiceRepository(db)
    service = InvoiceService(invoice_repo)
    invoices = await service.get_invoices_by_user(user_id, skip, limit)
    return [InvoiceResponse.model_validate(invoice) for invoice in invoices]


@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> InvoiceResponse:
    invoice_repo = InvoiceRepository(db)
    service = InvoiceService(invoice_repo)
    invoice = await service.get_invoice(invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return InvoiceResponse.model_validate(invoice)


@router.patch("/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: uuid.UUID,
    update_data: InvoiceUpdate,
    db: AsyncSession = Depends(get_db),
) -> InvoiceResponse:
    invoice_repo = InvoiceRepository(db)
    service = InvoiceService(invoice_repo)
    invoice = await service.get_invoice(invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    updated = await service.update_invoice(invoice, update_data)
    return InvoiceResponse.model_validate(updated)

