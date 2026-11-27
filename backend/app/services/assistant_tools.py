from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.advance import AdvanceEntry
from app.models.invoice import Invoice
from app.models.reconciliation import ReconciliationRow, ReconciliationRun
from app.services.advances import reconcile_advance
from app.services.gst_validation import validate_invoice


def _invoices(db: Session):
    return db.scalars(select(Invoice).order_by(Invoice.id)).all()


def _ref(inv: Invoice) -> dict:
    return {"invoice_id": inv.id, "document_id": inv.document_id,
            "supplier": inv.supplier_name, "invoice_number": inv.invoice_number}


def total_taxable(db):
    invs = _invoices(db)
    if not invs:
        return {"answer": None, "message": "No invoices have been processed yet."}
    return {"answer": sum(i.taxable_amount or 0 for i in invs),
            "evidence": [{**_ref(i), "taxable_amount": i.taxable_amount} for i in invs]}


def total_gst(db):
    invs = _invoices(db)
    if not invs:
        return {"answer": None, "message": "No invoices have been processed yet."}
    return {"answer": {"cgst": sum(i.cgst or 0 for i in invs),
                       "sgst": sum(i.sgst or 0 for i in invs),
                       "igst": sum(i.igst or 0 for i in invs)},
            "evidence": [{**_ref(i), "cgst": i.cgst, "sgst": i.sgst, "igst": i.igst}
                         for i in invs]}


def top_supplier_by_billing(db):
    row = db.execute(
        select(Invoice.supplier_name, func.sum(Invoice.invoice_total).label("t"))
        .group_by(Invoice.supplier_name).order_by(func.sum(Invoice.invoice_total).desc())
    ).first()
    if row is None:
        return {"answer": None, "message": "No invoices have been processed yet."}
    evidence = [{**_ref(i), "invoice_total": i.invoice_total}
                for i in _invoices(db) if i.supplier_name == row[0]]
    return {"answer": {"supplier": row[0], "total_billed": row[1]}, "evidence": evidence}


def mismatched_gst_invoices(db):
    bad = []
    for inv in _invoices(db):
        result = validate_invoice({k: getattr(inv, k) for k in (
            "gstin", "taxable_amount", "cgst", "sgst", "igst", "invoice_total")})
        if not result["is_valid"]:
            bad.append({**_ref(inv), "issues": result["issues"]})
    summary = [
        {"supplier": b["supplier"], "invoice_number": b["invoice_number"],
         "problems": [i["message"] for i in b["issues"]]}
        for b in bad
    ]
    return {"answer": {"count": len(bad), "invoices": summary}, "evidence": bad}


def remaining_advance(db):
    entries = db.scalars(select(AdvanceEntry).order_by(AdvanceEntry.id)).all()
    if not entries:
        return {"answer": None, "message": "No advance entries have been recorded."}
    billed = dict(db.execute(
        select(Invoice.supplier_name, func.sum(Invoice.invoice_total))
        .group_by(Invoice.supplier_name)).all())
    per_supplier = {}
    for e in entries:
        s = per_supplier.setdefault(e.supplier_name, {"received": 0, "adjusted": 0})
        s[e.entry_type] += e.amount
    suppliers = [
        {"supplier": name, **reconcile_advance(v["received"], v["adjusted"], billed.get(name) or 0)}
        for name, v in sorted(per_supplier.items())
    ]
    return {
        "answer": {"total_remaining": sum(s["remaining_advance"] for s in suppliers),
                   "suppliers": suppliers},
        "evidence": [{"entry_id": e.id, "supplier": e.supplier_name,
                      "type": e.entry_type, "amount": e.amount} for e in entries],
    }


def missing_invoices(db):
    run_id = db.scalar(select(func.max(ReconciliationRun.id)))
    if run_id is None:
        return {"answer": None, "message": "No reconciliation has been run yet."}
    rows = db.scalars(select(ReconciliationRow).where(
        ReconciliationRow.run_id == run_id,
        ReconciliationRow.status.in_(["MISSING_IN_STATEMENT", "MISSING_IN_REGISTER"]),
    )).all()
    items = [{"supplier": r.supplier_original, "invoice_number": r.invoice_number,
              "status": r.status} for r in rows]
    return {"answer": {"count": len(rows), "items": items}, "run_id": run_id,
            "evidence": [{"status": r.status, "supplier": r.supplier_original,
                          "invoice_number": r.invoice_number, "reason": r.reason}
                         for r in rows]}


TOOLS = {
    "total_taxable": total_taxable,
    "total_gst": total_gst,
    "top_supplier_by_billing": top_supplier_by_billing,
    "mismatched_gst_invoices": mismatched_gst_invoices,
    "remaining_advance": remaining_advance,
    "missing_invoices": missing_invoices,
}