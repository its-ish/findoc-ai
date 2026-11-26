from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    supplier_name: Mapped[str | None] = mapped_column(String(255))
    gstin: Mapped[str | None] = mapped_column(String(15))
    invoice_number: Mapped[str | None] = mapped_column(String(50))
    invoice_date: Mapped[date | None] = mapped_column(Date)
    taxable_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    cgst: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    sgst: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    igst: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    invoice_total: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    is_reviewed: Mapped[bool] = mapped_column(default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )