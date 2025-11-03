import base64
import logging
import uuid
from typing import Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invoice import InvoiceStatus
from app.repositories.invoice_repository import InvoiceRepository
from app.services.extraction_service import ExtractionService
from app.services.validation_service import ValidationService
from app.services.logging_service import LoggingService
from app.services.sap_service import SapService
from app.models.system_log import LogType
from app.utils.supabase_client import get_supabase_client

logger = logging.getLogger(__name__)


async def process_invoice_task(
    invoice_id: uuid.UUID,
    db_session: AsyncSession,
    extraction_service: ExtractionService,
    validation_service: ValidationService,
    logging_service: LoggingService,
    sap_service: SapService,
) -> None:
    invoice_repo = InvoiceRepository(db_session)

    try:
        invoice = await invoice_repo.get_by_id(invoice_id)
        if not invoice:
            logger.error(f"Invoice {invoice_id} not found")
            return

        invoice.status = InvoiceStatus.PROCESSING
        await invoice_repo.update(invoice)

        await logging_service.log_processing_step(
            str(invoice_id),
            LogType.UPLOAD,
            f"Invoice {invoice_id} processing started",
            "processing",
        )

        supabase = get_supabase_client()

        file_ext = invoice.file_path.split(".")[-1].lower()

        if file_ext in ["png", "jpg", "jpeg"]:
            file_response = supabase.storage.from_("invoices").download(invoice.file_path)
            if file_response:
                image_base64 = base64.b64encode(file_response).decode("utf-8")

                extraction_result = await extraction_service.extract_from_image(
                    image_base64,
                    str(invoice_id),
                )

                invoice.extracted_data = extraction_result["extracted_data"]
                invoice.confidence_scores = extraction_result["confidence_scores"]
                invoice.status = InvoiceStatus.EXTRACTED
                await invoice_repo.update(invoice)

                await logging_service.log_processing_step(
                    str(invoice_id),
                    LogType.EXTRACT,
                    f"Extraction completed for invoice {invoice_id}",
                    "success",
                    {"confidence_scores": extraction_result["confidence_scores"]},
                )

                validation_result = await validation_service.validate_invoice(
                    extraction_result["extracted_data"],
                    str(invoice_id),
                )

                if validation_result["is_valid"]:
                    invoice.status = InvoiceStatus.VALIDATED
                    await logging_service.log_processing_step(
                        str(invoice_id),
                        LogType.VALIDATE,
                        f"Invoice {invoice_id} validation passed",
                        "success",
                    )
                else:
                    invoice.status = InvoiceStatus.FLAGGED
                    invoice.validation_errors = validation_result["validation_errors"]
                    await logging_service.log_processing_step(
                        str(invoice_id),
                        LogType.VALIDATE,
                        f"Invoice {invoice_id} validation failed",
                        "error",
                        {"errors": validation_result["validation_errors"]},
                    )

                await invoice_repo.update(invoice)

                if validation_result["is_valid"]:
                    sap_result = await sap_service.send_to_sap(
                        str(invoice_id),
                        extraction_result["extracted_data"],
                    )

                    if sap_result["success"]:
                        invoice.status = InvoiceStatus.INTEGRATED
                        invoice.sap_integration_status = "completed"
                        invoice.sap_response = sap_result["response"]
                    else:
                        invoice.sap_integration_status = "failed"
                        invoice.sap_response = sap_result

                    await invoice_repo.update(invoice)

                    await logging_service.log_processing_step(
                        str(invoice_id),
                        LogType.INTEGRATE,
                        f"SAP integration completed for invoice {invoice_id}",
                        "success" if sap_result["success"] else "error",
                        sap_result,
                    )
            else:
                raise Exception(f"Failed to download file {invoice.file_path}")
        else:
            raise NotImplementedError(f"File type {file_ext} not yet supported")

    except Exception as e:
        logger.error(f"Error processing invoice {invoice_id}: {e}", exc_info=True)
        try:
            invoice = await invoice_repo.get_by_id(invoice_id)
            if invoice:
                invoice.status = InvoiceStatus.FLAGGED
                await invoice_repo.update(invoice)
            await logging_service.log_processing_step(
                str(invoice_id),
                LogType.EXTRACT,
                f"Processing failed for invoice {invoice_id}: {str(e)}",
                "error",
                {"error": str(e)},
            )
        except Exception as update_error:
            logger.error(f"Failed to update invoice status after error: {update_error}", exc_info=True)


