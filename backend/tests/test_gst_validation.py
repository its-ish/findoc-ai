from decimal import Decimal as D

from app.services.gst_validation import validate_invoice

GOOD = dict(gstin="33AAAAA0000A1Z5", taxable_amount=D("30000"),
            cgst=D("2700"), sgst=D("2700"), igst=D("0"), invoice_total=D("35400"))


def codes(inv):
    return [i["code"] for i in validate_invoice(inv)["issues"]]


def test_valid_invoice():
    result = validate_invoice(GOOD)
    assert result["is_valid"] and result["total_gst"] == D("5400")


def test_wrong_total():
    assert "TOTAL_MISMATCH" in codes({**GOOD, "invoice_total": D("36000")})


def test_cgst_sgst_mismatch():
    assert "CGST_SGST_MISMATCH" in codes({**GOOD, "sgst": D("2000")})


def test_mixed_tax_types():
    assert "MIXED_TAX_TYPES" in codes({**GOOD, "igst": D("100")})


def test_missing_total():
    assert "MISSING_TOTAL" in codes({**GOOD, "invoice_total": None})


def test_igst_invoice_valid():
    inv = {**GOOD, "cgst": D("0"), "sgst": D("0"), "igst": D("5400")}
    assert validate_invoice(inv)["is_valid"]


def test_greenfield_total_flagged():
    greenfield = dict(gstin="33CCCCC2222C1Z5", taxable_amount=D("20000"),
                      cgst=D("1800"), sgst=D("1800"), igst=D("0"),
                      invoice_total=D("24000"))
    result = validate_invoice(greenfield)
    assert not result["is_valid"]
    msg = next(i["message"] for i in result["issues"] if i["code"] == "TOTAL_MISMATCH")
    assert "23600" in msg