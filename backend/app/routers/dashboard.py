from sqlalchemy import func, select
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app.database import get_db
from app.models.invoice import Invoice
from app.models.reconciliation import ReconciliationRow, ReconciliationRun
from app.routers.advances import summary as advance_summary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(db: Session = Depends(get_db)):
    inv = db.execute(
        select(
            func.count(Invoice.id),
            func.coalesce(func.sum(Invoice.taxable_amount), 0),
            func.coalesce(func.sum(Invoice.cgst), 0),
            func.coalesce(func.sum(Invoice.sgst), 0),
            func.coalesce(func.sum(Invoice.igst), 0),
            func.coalesce(func.sum(Invoice.invoice_total), 0),
        )
    ).one()

    latest_run = db.scalar(select(func.max(ReconciliationRun.id)))
    recon = {}
    if latest_run:
        recon = dict(db.execute(
            select(ReconciliationRow.status, func.count())
            .where(ReconciliationRow.run_id == latest_run)
            .group_by(ReconciliationRow.status)
        ).all())

    advances = advance_summary(db)
    return {
        "invoices_processed": inv[0],
        "total_taxable": inv[1],
        "total_cgst": inv[2],
        "total_sgst": inv[3],
        "total_igst": inv[4],
        "total_invoice_value": inv[5],
        "reconciliation_run_id": latest_run,
        "matched": recon.get("MATCHED", 0),
        "mismatched": recon.get("AMOUNT_MISMATCH", 0),
        "missing": recon.get("MISSING_IN_STATEMENT", 0) + recon.get("MISSING_IN_REGISTER", 0),
        "duplicates": recon.get("DUPLICATE", 0),
        "needs_review": recon.get("REVIEW_SUPPLIER_NAME", 0),
        "remaining_advance": sum(a["remaining_advance"] for a in advances),
    }