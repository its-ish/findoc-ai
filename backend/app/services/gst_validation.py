from decimal import Decimal

ZERO = Decimal("0")
STANDARD_RATES = [Decimal(r) for r in ("0", "0.25", "3", "5", "12", "18", "28")]
TOLERANCE = Decimal("0.01")


def _v(value):
    return ZERO if value is None else Decimal(value)


def validate_invoice(inv: dict) -> dict:
    issues = []

    def add(severity, code, message):
        issues.append({"severity": severity, "code": code, "message": message})

    taxable, total = inv.get("taxable_amount"), inv.get("invoice_total")
    if taxable is None:
        add("error", "MISSING_TAXABLE", "Taxable amount is missing.")
    if total is None:
        add("error", "MISSING_TOTAL", "Invoice total is missing.")

    cgst, sgst, igst = _v(inv.get("cgst")), _v(inv.get("sgst")), _v(inv.get("igst"))
    total_gst = cgst + sgst + igst

    if abs(cgst - sgst) > TOLERANCE:
        add("error", "CGST_SGST_MISMATCH",
            f"CGST ({cgst}) and SGST ({sgst}) should be equal.")

    if (cgst or sgst) and igst:
        add("error", "MIXED_TAX_TYPES",
            "Invoice has both CGST/SGST and IGST. Only one type applies.")

    if taxable is not None and total is not None:
        expected = Decimal(taxable) + total_gst
        if abs(expected - Decimal(total)) > TOLERANCE:
            add("error", "TOTAL_MISMATCH",
                f"Invoice total is {total} but taxable ({taxable}) + GST "
                f"({total_gst}) = {expected}.")

    if taxable and Decimal(taxable) > 0:
        rate = total_gst / Decimal(taxable) * 100
        if not any(abs(rate - r) <= Decimal("0.05") for r in STANDARD_RATES):
            add("warning", "UNUSUAL_RATE",
                f"Effective GST rate is {rate:.2f}%, not a standard slab.")

    gstin = inv.get("gstin")
    if not gstin:
        add("warning", "MISSING_GSTIN", "GSTIN is missing.")
    elif not _gstin_ok(gstin):
        add("warning", "BAD_GSTIN_FORMAT", f"GSTIN '{gstin}' has an invalid format.")

    return {
        "total_gst": total_gst,
        "is_valid": not any(i["severity"] == "error" for i in issues),
        "issues": issues,
        "note": "Arithmetic validation only. This is not a legal GST compliance check.",
    }


def _gstin_ok(gstin: str) -> bool:
    import re
    return bool(re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]", gstin)) 