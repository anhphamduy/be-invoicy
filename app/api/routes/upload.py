import uuid
import logging
from typing import List

from dependency_injector.wiring import inject
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db
from app.containers import Container
from app.repositories.invoice_repository import InvoiceRepository
from app.services.invoice_service import InvoiceService
from app.schemas.invoice import InvoiceCreate
from app.schemas.upload import UploadResponse
from app.tasks.process_invoice import process_invoice_task
from app.utils.supabase_client import get_supabase_client
from app.services.extraction_service import ExtractionService
from app.services.validation_service import ValidationService
from app.services.logging_service import LoggingService
from app.services.sap_service import SapService
from app.repositories.field_config_repository import FieldConfigRepository
from app.repositories.log_repository import LogRepository

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=List[UploadResponse])
@inject
async def upload_invoices(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db),
    openai_client = Depends(lambda: Container().openai_client()),
) -> List[UploadResponse]:
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    supabase = get_supabase_client()
    responses = []

    for file in files:
        try:
            file_content = await file.read()
            file_path = f"{user_id}/{file.filename}"

            supabase.storage.from_("invoices").upload(
                file_path,
                file_content,
                file_options={"content-type": file.content_type},
            )

            invoice_data = InvoiceCreate(
                user_id=user_id,
                file_path=file_path,
            )

            invoice_repo = InvoiceRepository(db)
            service = InvoiceService(invoice_repo)
            invoice = await service.create_invoice(invoice_data)

            field_config_repo = FieldConfigRepository(db)
            log_repo = LogRepository(db)

            extraction_service = ExtractionService(
                openai_client,
                field_config_repo,
            )
            validation_service = ValidationService(field_config_repo, log_repo)
            logging_service = LoggingService(log_repo)
            sap_service = SapService(log_repo)

            background_tasks.add_task(
                process_invoice_task,
                invoice.id,
                db,
                extraction_service,
                validation_service,
                logging_service,
                sap_service,
            )

            responses.append(
                UploadResponse(
                    invoice_id=invoice.id,
                    message=f"File {file.filename} uploaded successfully",
                    status="pending",
                )
            )

        except Exception as e:
            logger.error(f"Failed to upload file {file.filename}: {e}", exc_info=True)
            responses.append(
                UploadResponse(
                    invoice_id=uuid.uuid4(),
                    message=f"Failed to upload {file.filename}: {str(e)}",
                    status="error",
                )
            )

    return responses

