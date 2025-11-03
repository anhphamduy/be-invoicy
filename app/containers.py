from dependency_injector import containers, providers

from app.config import settings
from app.database import AsyncSessionLocal
from app.utils.supabase_client import get_supabase_client
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.field_config_repository import FieldConfigRepository
from app.repositories.log_repository import LogRepository
from app.services.invoice_service import InvoiceService
from app.services.extraction_service import ExtractionService
from app.services.validation_service import ValidationService
from app.services.logging_service import LoggingService
from app.services.sap_service import SapService
from openai import AsyncOpenAI


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.api.routes.invoices",
            "app.api.routes.upload",
            "app.api.routes.settings",
            "app.api.routes.sap",
            "app.api.routes.logs",
            "app.containers",
        ]
    )

    config = providers.Configuration()

    config.openai_api_key.from_value(settings.openai_api_key)

    db_session = providers.Factory(
        AsyncSessionLocal
    )

    supabase_client = providers.Singleton(
        get_supabase_client
    )

    openai_client = providers.Singleton(
        AsyncOpenAI,
        api_key=config.openai_api_key,
    )

    invoice_repository = providers.Factory(
        InvoiceRepository,
        session=db_session,
    )

    field_config_repository = providers.Factory(
        FieldConfigRepository,
        session=db_session,
    )

    log_repository = providers.Factory(
        LogRepository,
        session=db_session,
    )

    invoice_service = providers.Factory(
        InvoiceService,
        invoice_repo=invoice_repository,
    )

    extraction_service = providers.Factory(
        ExtractionService,
        openai_client=openai_client,
        field_config_repo=field_config_repository,
    )

    validation_service = providers.Factory(
        ValidationService,
        field_config_repo=field_config_repository,
        log_repo=log_repository,
    )

    logging_service = providers.Factory(
        LoggingService,
        log_repo=log_repository,
    )

    sap_service = providers.Factory(
        SapService,
        log_repo=log_repository,
    )

