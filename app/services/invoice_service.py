import uuid
import logging
from typing import Optional, List

from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.schemas.invoice import InvoiceCreate, InvoiceUpdate

logger = logging.getLogger(__name__)


class InvoiceService:
    def __init__(self, invoice_repo: InvoiceRepository):
        self.invoice_repo = invoice_repo

    async def create_invoice(self, invoice_data: InvoiceCreate) -> Invoice:
        invoice = Invoice(
            user_id=invoice_data.user_id,
            file_path=invoice_data.file_path,
            status=invoice_data.status,
        )
        return await self.invoice_repo.create(invoice)

    async def get_invoice(self, invoice_id: uuid.UUID) -> Optional[Invoice]:
        return await self.invoice_repo.get_by_id(invoice_id)

    async def get_invoices_by_user(self, user_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Invoice]:
        return await self.invoice_repo.get_by_user_id(user_id, skip, limit)

    async def update_invoice(self, invoice: Invoice, update_data: InvoiceUpdate) -> Invoice:
        if update_data.extracted_data is not None:
            invoice.extracted_data = update_data.extracted_data
        if update_data.status is not None:
            invoice.status = update_data.status
        if update_data.confidence_scores is not None:
            invoice.confidence_scores = update_data.confidence_scores
        if update_data.validation_errors is not None:
            invoice.validation_errors = update_data.validation_errors
        if update_data.sap_integration_status is not None:
            invoice.sap_integration_status = update_data.sap_integration_status
        if update_data.sap_response is not None:
            invoice.sap_response = update_data.sap_response

        return await self.invoice_repo.update(invoice)

