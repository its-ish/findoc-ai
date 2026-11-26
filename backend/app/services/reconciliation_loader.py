import re
from decimal import Decimal

from app.services.extraction import extract_table

COMPANY_SUFFIXES = r"\b(pvt|private|ltd|limited|llp|inc|co|company)\b"
AMOUNT_FIELDS = ["taxable", "cgst", "sgst", "igst", "total"]


def normalize_supplier(name: str) -> str:
    text = re.sub(r"[^\w\s]", " ", str(name).lower())
    text = re.sub(COMPANY_SUFFIXES, " ", text)
    return " ".join(text.split())


def normalize_invoice_no(value) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(value).upper())


def _money(value) -> Decimal:
    if value is None or str(value).strip() in ("", "nan"):
        return Decimal("0")
    return Decimal(str(value).replace(",", ""))


def load_records(path: str) -> list[dict]:
    records = []
    for row_number, row in enumerate(extract_table(path), start=2):
        record = {
            "row_number": row_number,
            "supplier_original": str(row["supplier"]),
            "supplier_normalized": normalize_supplier(row["supplier"]),
            "invoice_no_original": str(row["invoice_no"]),
            "invoice_no_normalized": normalize_invoice_no(row["invoice_no"]),
        }
        for field in AMOUNT_FIELDS:
            record[field] = _money(row.get(field))
        records.append(record)
    return records