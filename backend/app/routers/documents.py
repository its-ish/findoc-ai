import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentOut

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = Path("uploads")
ALLOWED_TYPES = {".pdf": "pdf", ".xlsx": "xlsx", ".csv": "csv"}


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
    stored_path.write_bytes(file.file.read())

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