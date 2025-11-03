import json
import base64
import logging
from typing import Dict, Any, List

from openai import AsyncOpenAI

from app.repositories.field_config_repository import FieldConfigRepository

logger = logging.getLogger(__name__)


class ExtractionService:
    def __init__(self, openai_client: AsyncOpenAI, field_config_repo: FieldConfigRepository):
        self.openai_client = openai_client
        self.field_config_repo = field_config_repo

    async def extract_from_image(
        self,
        image_base64: str,
        invoice_id: str,
    ) -> Dict[str, Any]:
        field_configs = await self.field_config_repo.get_all()

        field_schema = {}
        field_descriptions = []

        for field in field_configs:
            field_schema[field.field_name] = {
                "type": field.field_type if isinstance(field.field_type, str) else field.field_type.value,
                "description": field.prompt_instruction or f"Extract {field.display_name}",
                "required": field.is_required,
            }
            field_descriptions.append(
                f"- {field.field_name} ({field.display_name}): {field.prompt_instruction or 'Extract this field'}"
            )

        system_prompt = f"""You are an expert invoice extraction system. Extract the following fields from the invoice image:

{chr(10).join(field_descriptions)}

Return ONLY a valid JSON object with the extracted fields. Do not include any explanation or markdown formatting.
Each field should match the field_name exactly as specified.
For date fields, use ISO 8601 format (YYYY-MM-DD).
For currency/number fields, return as numbers (not strings).
If a field is not found, use null for that field."""

        user_prompt = f"""Extract invoice data and return as JSON. Field names must match exactly: {', '.join([f.field_name for f in field_configs])}

JSON Schema:
{json.dumps(field_schema, indent=2)}"""

        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": [
                        {"type": "text", "text": user_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "high"
                            }
                        }
                    ]}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
            )

            content = response.choices[0].message.content
            extracted_data = json.loads(content)

            confidence_scores = {}
            for field in field_configs:
                if field.field_name in extracted_data and extracted_data[field.field_name] is not None:
                    confidence_scores[field.field_name] = 0.85
                else:
                    confidence_scores[field.field_name] = 0.0

            return {
                "extracted_data": extracted_data,
                "confidence_scores": confidence_scores,
            }

        except Exception as e:
            logger.error(f"Extraction failed for invoice {invoice_id}: {e}", exc_info=True)
            raise

    async def extract_from_pdf(self, pdf_path: str, invoice_id: str) -> Dict[str, Any]:
        raise NotImplementedError("PDF extraction not yet implemented")

