import logging
from typing import Dict, Any, Optional

import httpx

from app.config import settings
from app.repositories.log_repository import LogRepository

logger = logging.getLogger(__name__)


class SapService:
    def __init__(self, log_repo: LogRepository):
        self.log_repo = log_repo
        self.endpoint = settings.sap_mock_endpoint

    async def send_to_sap(
        self,
        invoice_id: str,
        invoice_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.endpoint,
                    json=invoice_data,
                )

                response_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {"status": "received"}

                await self.log_repo.create_sap_log(
                    invoice_id=invoice_id,
                    request_payload=invoice_data,
                    response_payload=response_data,
                    status_code=response.status_code,
                    error_message=None if response.is_success else f"HTTP {response.status_code}",
                )

                return {
                    "success": response.is_success,
                    "status_code": response.status_code,
                    "response": response_data,
                }

        except Exception as e:
            logger.error(f"Failed to send invoice {invoice_id} to SAP: {e}", exc_info=True)

            await self.log_repo.create_sap_log(
                invoice_id=invoice_id,
                request_payload=invoice_data,
                response_payload=None,
                status_code=None,
                error_message=str(e),
            )

            return {
                "success": False,
                "status_code": None,
                "response": None,
                "error": str(e),
            }

