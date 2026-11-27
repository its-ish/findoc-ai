from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ReconciliationRun(Base):
    __tablename__ = "reconciliation_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    register_document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    statement_document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ReconciliationRow(Base):
    __tablename__ = "reconciliation_rows"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("reconciliation_runs.id"))
    status: Mapped[str] = mapped_column(String(30))
    reason: Mapped[str] = mapped_column(Text)
    supplier_original: Mapped[str] = mapped_column(String(255))
    supplier_normalized: Mapped[str] = mapped_column(String(255))
    invoice_number: Mapped[str] = mapped_column(String(50))
    register_row: Mapped[int | None] = mapped_column(Integer)
    statement_row: Mapped[int | None] = mapped_column(Integer)
    register_total: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    statement_total: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))