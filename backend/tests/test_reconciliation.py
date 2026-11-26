from pathlib import Path

from app.services.reconciliation import reconcile, summarize
from app.services.reconciliation_loader import load_records

SAMPLES = Path(__file__).resolve().parents[2] / "sample_data"


def run():
    reg = load_records(str(SAMPLES / "purchase_register.xlsx"))
    stm = load_records(str(SAMPLES / "supplier_statement.csv"))
    return reconcile(reg, stm)


def test_summary_counts():
    assert summarize(run()) == {"MATCHED": 2, "AMOUNT_MISMATCH": 1, "DUPLICATE": 1,
 "MISSING_IN_STATEMENT": 1, "MISSING_IN_REGISTER": 1}


def test_bluewave_mismatch_reason():
    row = next(r for r in run() if r["status"] == "AMOUNT_MISMATCH")
    assert "igst" in row["reason"] and "9500" in row["reason"]


def test_duplicate_points_to_first_row():
    row = next(r for r in run() if r["status"] == "DUPLICATE")
    assert "row 5" in row["reason"]