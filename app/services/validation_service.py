import logging
from typing import Dict, Any, List

from app.repositories.field_config_repository import FieldConfigRepository
from app.repositories.log_repository import LogRepository
from app.models.system_log import LogType

logger = logging.getLogger(__name__)


class ValidationService:
    def __init__(
        self,
        field_config_repo: FieldConfigRepository,
        log_repo: LogRepository,
    ):
        self.field_config_repo = field_config_repo
        self.log_repo = log_repo

    async def validate_invoice(
        self,
        extracted_data: Dict[str, Any],
        invoice_id: str,
    ) -> Dict[str, Any]:
        field_configs = await self.field_config_repo.get_all()
        validation_errors = {}

        for field_config in field_configs:
            field_name = field_config.field_name
            field_value = extracted_data.get(field_name)

            if field_config.is_required and (field_value is None or field_value == ""):
                validation_errors[field_name] = f"{field_config.display_name} is required but was not found"

            if field_config.validation_rule_id:
                await self._apply_validation_rule(
                    field_config,
                    field_value,
                    validation_errors,
                )

        if validation_errors:
            await self.log_repo.create_system_log(
                log_type=LogType.VALIDATE,
                message=f"Validation errors found for invoice {invoice_id}",
                invoice_id=invoice_id,
                metadata={"errors": validation_errors},
            )

        return {
            "is_valid": len(validation_errors) == 0,
            "validation_errors": validation_errors,
        }

    async def _apply_validation_rule(
        self,
        field_config,
        field_value: Any,
        validation_errors: Dict[str, str],
    ) -> None:
        if not field_config.validation_rule_id:
            return

