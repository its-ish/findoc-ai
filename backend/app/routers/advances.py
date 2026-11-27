from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.advance import AdvanceEntry
from app.models.invoice import Invoice
from app.services.advances import reconcile_advance

router = APIRouter(prefix="/advances", tags=["advances"])


class AdvanceIn(BaseModel):
    supplier_name: str
    entry_type: str = Field(pattern="^(received|adjusted)$")
    amount: Decimal = Field(gt=0)
    entry_date: date | None = None
    reference: str | None = None


@router.post("")
def add_entry(entry: AdvanceIn, db: Session = Depends(get_db)):
    row = AdvanceEntry(**entry.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id}


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    sums = db.execute(
        select(AdvanceEntry.supplier_name, AdvanceEntry.entry_type,
               func.sum(AdvanceEntry.amount))
        .group_by(AdvanceEntry.supplier_name, AdvanceEntry.entry_type)
    ).all()
    invoiced = dict(db.execute(
        select(Invoice.supplier_name, func.sum(Invoice.invoice_total))
        .group_by(Invoice.supplier_name)
    ).all())

    by_supplier: dict[str, dict] = {}
    for name, kind, total in sums:
        by_supplier.setdefault(name, {"received": Decimal(0), "adjusted": Decimal(0)})
        by_supplier[name][kind] = total

    return [
        {"supplier_name": name,
         **reconcile_advance(v["received"], v["adjusted"], invoiced.get(name) or 0)}
        for name, v in sorted(by_supplier.items())
    ]