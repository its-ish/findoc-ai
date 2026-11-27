from pathlib import Path

from decimal import Decimal as D
from app.services.reconciliation_loader import normalize_supplier, normalize_invoice_no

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


def rec(supplier, number, row=2):
    return {
        "row_number": row,
        "supplier_original": supplier,
        "supplier_normalized": normalize_supplier(supplier),
        "invoice_no_original": number,
        "invoice_no_normalized": normalize_invoice_no(number),
        "taxable": D("100"), "cgst": D("9"), "sgst": D("9"),
        "igst": D("0"), "total": D("118"),
    }


def test_different_supplier_same_invoice_number_needs_review():
    result = reconcile([rec("Sunrise Trading Co", "INV-9")],
                       [rec("Sunrise Traders", "INV-9")])
    assert any(r["status"] == "REVIEW_SUPPLIER_NAME" for r in result)


def test_unrelated_missing_invoice_not_flagged_for_review():
    result = reconcile([rec("Alpha", "A-1")], [rec("Beta", "B-2")])
    assert not any(r["status"] == "REVIEW_SUPPLIER_NAME" for r in result)