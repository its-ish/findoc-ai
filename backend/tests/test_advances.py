from decimal import Decimal as D

from app.services.advances import reconcile_advance


def test_example_from_brief():
    r = reconcile_advance(D("1800000"), D("1000000"))
    assert r["remaining_advance"] == D("800000")
    assert r["issues"] == []


def test_over_adjusted_flagged():
    r = reconcile_advance(D("100"), D("150"))
    assert "OVER_ADJUSTED" in r["issues"]
    assert r["remaining_advance"] == D("-50")


def test_outstanding():
    r = reconcile_advance(D("500"), D("200"), invoiced=D("1000"))
    assert r["outstanding_amount"] == D("800")