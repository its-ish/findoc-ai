import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.document import Document
from app.models.reconciliation import ReconciliationRow, ReconciliationRun
from app.services.reconciliation import reconcile, summarize
from app.services.reconciliation_loader import load_records

router = APIRouter(prefix="/reconciliation", tags=["reconciliation"])

UPLOAD_DIR = Path("uploads")
TABLE_TYPES = {".xlsx": "xlsx", ".csv": "csv"}


def _save(file: UploadFile, db: Session) -> Document:
    ext = Path(file.filename).suffix.lower()
    if ext not in TABLE_TYPES:
        raise HTTPException(400, f"{file.filename}: upload an XLSX or CSV file.")
    UPLOAD_DIR.mkdir(exist_ok=True)
    path = UPLOAD_DIR / f"{uuid.uuid4().hex}{ext}"
    path.write_bytes(file.file.read())
    doc = Document(original_filename=file.filename, stored_path=str(path),
                   file_type=TABLE_TYPES[ext], status="saved")
    db.add(doc)
    db.flush()
    return doc


def _row_values(result: dict) -> dict:
    reg = result.get("register") or (
        result["record"] if result.get("source") == "register" else None)
    stm = result.get("statement") or (
        result["record"] if result.get("source") == "statement" else None)
    main = reg or stm
    return {
        "status": result["status"],
        "reason": result["reason"],
        "supplier_original": main["supplier_original"],
        "supplier_normalized": main["supplier_normalized"],
        "invoice_number": main["invoice_no_original"],
        "register_row": reg["row_number"] if reg else None,
        "statement_row": stm["row_number"] if stm else None,
        "register_total": reg["total"] if reg else None,
        "statement_total": stm["total"] if stm else None,
    }


@router.post("/run")
def run_reconciliation(register_file: UploadFile = File(alias="register"),
                       statement: UploadFile = File(),
                       db: Session = Depends(get_db)):
    reg_doc = _save(register_file, db)
    stm_doc = _save(statement, db)
    try:
        results = reconcile(load_records(reg_doc.stored_path),
                            load_records(stm_doc.stored_path))
    except KeyError as missing:
        db.rollback()
        raise HTTPException(
            400, f"Missing expected column {missing}. Required: supplier, "
                 "invoice_no, taxable, cgst, sgst, igst, total.")

    run = ReconciliationRun(register_document_id=reg_doc.id,
                            statement_document_id=stm_doc.id)
    db.add(run)
    db.flush()
    for r in results:
        db.add(ReconciliationRow(run_id=run.id, **_row_values(r)))
    db.commit()
    return {"run_id": run.id, "summary": summarize(results)}


@router.get("/{run_id}")
def get_run(run_id: int, db: Session = Depends(get_db)):
    run = db.get(ReconciliationRun, run_id)
    if run is None:
        raise HTTPException(404, "Reconciliation run not found.")
    rows = db.scalars(select(ReconciliationRow)
                      .where(ReconciliationRow.run_id == run_id)
                      .order_by(ReconciliationRow.id)).all()
    counts: dict[str, int] = {}
    for row in rows:
        counts[row.status] = counts.get(row.status, 0) + 1
    return {
        "run_id": run.id,
        "summary": counts,
        "rows": [
            {c: getattr(row, c) for c in (
                "status", "reason", "supplier_original", "supplier_normalized",
                "invoice_number", "register_row", "statement_row",
                "register_total", "statement_total")}
            for row in rows
        ],
    }