from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session


from app.database import get_db
from app.models.invoice import Invoice
from app.services.gst_validation import validate_invoice

from app.models.document import Document
from app.schemas.invoice import InvoiceOut, InvoiceUpdate


router = APIRouter(prefix="/invoices", tags=["invoices"])

FIELDS = ["gstin", "taxable_amount", "cgst", "sgst", "igst", "invoice_total"]


def _as_dict(invoice: Invoice) -> dict:
    return {name: getattr(invoice, name) for name in FIELDS}


@router.get("", response_model=list[InvoiceOut])
def list_invoices(db: Session = Depends(get_db)):
    return db.scalars(select(Invoice).order_by(Invoice.id)).all()


@router.get("/{invoice_id}/validate")
def validate(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.get(Invoice, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found.")
    return validate_invoice(_as_dict(invoice))


@router.put("/{invoice_id}")
def review_invoice(
    invoice_id: int, update: InvoiceUpdate, db: Session = Depends(get_db)
):
    invoice = db.get(Invoice, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found.")

    for name, value in update.model_dump(exclude_unset=True).items():
        setattr(invoice, name, value)
    invoice.is_reviewed = True

    document = db.get(Document, invoice.document_id)
    if document is not None:
        document.status = "saved"

    db.commit()
    db.refresh(invoice)
    return {
        "invoice": InvoiceOut.model_validate(invoice),
        "validation": validate_invoice(_as_dict(invoice)),
    }