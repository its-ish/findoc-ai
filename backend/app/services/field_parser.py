import re
from decimal import Decimal
from datetime import date, datetime

GSTIN_PATTERN = r"\b(\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d])\b"


def _find(pattern: str, text: str):
    match = re.search(pattern, text, flags=re.IGNORECASE)
    return match.group(1).strip() if match else None


def _amount(label: str, text: str):
    value = _find(rf"{label}\s*:?\s*([\d,]+(?:\.\d+)?)", text)
    return Decimal(value.replace(",", "")) if value else None


def parse_invoice_text(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return {
        "supplier_name": lines[0] if lines else None,
        "gstin": _find(GSTIN_PATTERN, text),
        "invoice_number": _find(r"Invoice\s*No\.?\s*:?\s*(\S+)", text),
        "invoice_date": _find(r"Invoice\s*Date\s*:?\s*([\d/\-\.]+)", text),
        "taxable_amount": _amount("Taxable Amount", text),
        "cgst": _amount("CGST", text),
        "sgst": _amount("SGST", text),
        "igst": _amount("IGST", text),
        "invoice_total": _amount("Total Amount", text),
    }
def parse_date(value):
    if not value:
        return None
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None