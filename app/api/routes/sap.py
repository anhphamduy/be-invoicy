from typing import Dict, Any

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class SapRequest(BaseModel):
    invoice_number: str = None
    invoice_date: str = None
    vendor: str = None
    amount: float = None
    tax: float = None
    currency: str = None


@router.post("/mock")
async def mock_sap_endpoint(request: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "status": "success",
        "message": "Invoice data received successfully",
        "sap_id": "SAP-12345",
        "received_data": request,
    }

