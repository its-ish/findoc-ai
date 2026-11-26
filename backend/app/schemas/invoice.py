from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class InvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    document_id: int
    supplier_name: str | None
    gstin: str | None
    invoice_number: str | None
    invoice_date: date | None
    taxable_amount: Decimal | None
    cgst: Decimal | None
    sgst: Decimal | None
    igst: Decimal | None
    invoice_total: Decimal | None
    is_reviewed: bool


class InvoiceUpdate(BaseModel):
    supplier_name: str | None = None
    gstin: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    taxable_amount: Decimal | None = None
    cgst: Decimal | None = None
    sgst: Decimal | None = None
    igst: Decimal | None = None
    invoice_total: Decimal | None = None