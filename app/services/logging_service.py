import csv
import logging
import os
from datetime import datetime
from typing import Dict, Any, Optional

from app.config import settings
from app.repositories.log_repository import LogRepository
from app.models.system_log import LogType

logger = logging.getLogger(__name__)


class LoggingService:
    def __init__(self, log_repo: LogRepository):
        self.log_repo = log_repo
        self.log_file = settings.csv_log_file
        self._ensure_log_dir()

    def _ensure_log_dir(self) -> None:
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp",
                    "invoice_id",
                    "log_type",
                    "message",
                    "status",
                    "metadata"
                ])

    async def log_to_csv(
        self,
        invoice_id: str,
        log_type: LogType,
        message: str,
        status: str = "success",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            with open(self.log_file, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.utcnow().isoformat(),
                    invoice_id,
                    log_type.value,
                    message,
                    status,
                    str(metadata) if metadata else "",
                ])
        except Exception as e:
            logger.error(f"Failed to write to CSV log: {e}", exc_info=True)

    async def log_processing_step(
        self,
        invoice_id: str,
        log_type: LogType,
        message: str,
        status: str = "success",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        await self.log_to_csv(invoice_id, log_type, message, status, metadata)
        await self.log_repo.create_system_log(
            log_type=log_type,
            message=message,
            invoice_id=invoice_id,
            metadata=metadata,
        )

