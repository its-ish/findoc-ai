from decimal import Decimal

ZERO = Decimal("0")


def reconcile_advance(received, adjusted, invoiced=ZERO) -> dict:
    received, adjusted, invoiced = Decimal(received), Decimal(adjusted), Decimal(invoiced)
    remaining = received - adjusted
    issues = []
    if received < 0 or adjusted < 0 or invoiced < 0:
        issues.append("NEGATIVE_AMOUNT")
    if adjusted > received:
        issues.append("OVER_ADJUSTED")
    return {
        "total_received": received,
        "total_adjusted": adjusted,
        "remaining_advance": remaining,
        "total_invoiced": invoiced,
        "outstanding_amount": invoiced - adjusted,
        "issues": issues,
    }