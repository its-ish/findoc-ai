from decimal import Decimal as D
from pathlib import Path

from app.services.reconciliation_loader import (
    load_records, normalize_invoice_no, normalize_supplier,
)

SAMPLES = Path(__file__).resolve().parents[2] / "sample_data"


def test_supplier_suffix_removed():
    assert normalize_supplier("Sunrise Traders Pvt Ltd") == "sunrise traders"
    assert normalize_supplier("Sunrise Traders") == "sunrise traders"


def test_invoice_number_punctuation():
    assert normalize_invoice_no("GA/77") == normalize_invoice_no("ga-77") == "GA77"


def test_register_loads_five_rows():
    rows = load_records(str(SAMPLES / "purchase_register.xlsx"))
    assert len(rows) == 5
    assert rows[0]["total"] == D("118000")


def test_original_name_preserved():
    rows = load_records(str(SAMPLES / "supplier_statement.csv"))
    assert rows[0]["supplier_original"] == "Sunrise Traders Pvt Ltd"
    assert rows[0]["supplier_normalized"] == "sunrise traders"