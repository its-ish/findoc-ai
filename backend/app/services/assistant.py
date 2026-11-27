import json

from google import genai
from google.genai import types

from app.config import settings
from app.services.assistant_tools import TOOLS

TOOL_DESCRIPTIONS = {
    "total_taxable": "total taxable amount across all invoices",
    "total_gst": "total CGST, SGST and IGST across all invoices",
    "top_supplier_by_billing": "which supplier has the highest total billing",
    "mismatched_gst_invoices": "invoices whose GST or total amounts do not add up",
    "remaining_advance": "advance received, adjusted and remaining per supplier",
    "missing_invoices": "invoices missing from the register or the statement",
}


class AssistantUnavailable(Exception):
    pass


def _generate(prompt: str, as_json: bool = False) -> str:
    if not settings.gemini_api_key:
        raise AssistantUnavailable("No Gemini API key is configured.")
    client = genai.Client(api_key=settings.gemini_api_key)
    config = types.GenerateContentConfig(
        temperature=0,
        response_mime_type="application/json" if as_json else "text/plain",
    )
    try:
        response = client.models.generate_content(
            model=settings.gemini_model, contents=prompt, config=config
        )
        return response.text or ""
    except Exception as exc:
        raise AssistantUnavailable(f"Gemini request failed: {type(exc).__name__}: {str(exc)[:300]}"
        ) from exc


def pick_tool(question: str) -> str | None:
    tools = "\n".join(f"- {name}: {text}" for name, text in TOOL_DESCRIPTIONS.items())
    prompt = (
        "You route questions about financial records to one tool.\n"
        f"Available tools:\n{tools}\n\n"
        "Reply with JSON only, like {\"tool\": \"<name>\"}. "
        "If no tool can answer the question, reply {\"tool\": \"none\"}.\n\n"
        f"Question: {question}"
    )
    try:
        name = json.loads(_generate(prompt, as_json=True)).get("tool")
    except (json.JSONDecodeError, AttributeError):
        return None
    return name if name in TOOLS else None


def explain(question: str, result: dict) -> str:
    prompt = (
        "Answer the question in one or two plain sentences using ONLY the data "
        "below. Do not calculate, estimate or add facts. Copy numbers exactly as "
        "given, in Indian rupees. A field named count is a number of items, not an "
        "invoice number. Name suppliers or invoice numbers only when the data "
        "lists them, mention any issues or flags in the data, and never comment "
        "on information the data does not contain.\n\n"
        f"Question: {question}\n"
        f"Data: {json.dumps(result, default=str)}"
    )
    return _generate(prompt).strip()