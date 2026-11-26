import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentOut

from app.models.invoice import Invoice
from app.schemas.invoice import InvoiceOut
from app.services.extraction import extract_pdf_text
from app.services.field_parser import parse_date, parse_invoice_text

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = Path("uploads")
ALLOWED_TYPES = {".pdf": "pdf", ".xlsx": "xlsx", ".csv": "csv"}
MAX_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload", response_model=DocumentOut)
def upload_document(file: UploadFile, db: Session = Depends(get_db)):
    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload a PDF, XLSX or CSV file.",
        )

    UPLOAD_DIR.mkdir(exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}{extension}"
    stored_path = UPLOAD_DIR / stored_name
    content = file.file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 10 MB.")
    stored_path.write_bytes(content)

    document = Document(
        original_filename=file.filename,
        stored_path=str(stored_path),
        file_type=ALLOWED_TYPES[extension],
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.scalars(select(Document).order_by(Document.id.desc())).all()



@router.post("/{document_id}/extract", response_model=InvoiceOut)
def extract_document(document_id: int, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    if document.file_type != "pdf":
        raise HTTPException(
            status_code=400, detail="Field extraction supports PDF invoices only."
        )

    fields = parse_invoice_text(extract_pdf_text(document.stored_path))
    fields["invoice_date"] = parse_date(fields["invoice_date"])

    invoice = Invoice(document_id=document.id, **fields)
    document.status = "needs_review"
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice