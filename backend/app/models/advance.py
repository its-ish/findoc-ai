from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AdvanceEntry(Base):
    __tablename__ = "advance_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_name: Mapped[str] = mapped_column(String(255))
    entry_type: Mapped[str] = mapped_column(String(10))  # "received" or "adjusted"
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    entry_date: Mapped[date | None] = mapped_column(Date)
    reference: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )