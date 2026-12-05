import inspect
from decimal import Decimal

import pytest

from exercise import Line, invoice_totals, line_total, split_evenly


def test_ordinary_prices_and_exempt_invoices():
    # passes before the fix too: keep it passing
    lines = [Line("Book", "19.99", 2), Line("Bag", "5.00", 1)]
    totals = invoice_totals(lines, tax_exempt=True)
    assert totals.subtotal == Decimal("44.98")
    assert totals.tax == Decimal("0")
    assert totals.total == Decimal("44.98")
    with pytest.raises(ValueError):
        line_total(Line("Refund", "1.00", -1))


def test_even_split_and_single_payer():
    # passes before the fix too
    assert split_evenly(Decimal("9.00"), 3) == [Decimal("3.00")] * 3
    assert split_evenly(Decimal("12.34"), 1) == [Decimal("12.34")]


def test_amounts_are_decimal_cents():
    total = line_total(Line("Widget", "2.50", 3))
    assert isinstance(total, Decimal)
    assert str(total) == "7.50"


@pytest.mark.parametrize(
    ("unit_price", "quantity", "expected"),
    [
        ("0.145", 1, "0.15"),      # metered SMS: half a cent rounds up
        ("0.145", 3, "0.44"),      # 0.435 -> 0.44
        ("1.005", 7, "7.04"),      # 7.035 -> 7.04
        ("2.675", 1, "2.68"),
    ],
)
def test_line_totals_round_half_up_to_the_cent(unit_price, quantity, expected):
    assert str(line_total(Line("metered", unit_price, quantity))) == expected


def test_tax_rounds_half_up():
    totals = invoice_totals([Line("Widget", "1.25", 1)])   # tax is exactly 0.125
    assert totals.tax == Decimal("0.13")
    assert totals.total == Decimal("1.38")

    totals = invoice_totals([Line("Gadget", "0.45", 1)])   # tax is exactly 0.045
    assert totals.tax == Decimal("0.05")


@pytest.mark.parametrize(
    ("total", "people", "expected"),
    [
        ("10.00", 3, ["3.34", "3.33", "3.33"]),
        ("10.01", 3, ["3.34", "3.34", "3.33"]),
        ("0.05", 4, ["0.02", "0.01", "0.01", "0.01"]),
    ],
)
def test_split_shares_add_up_to_the_total(total, people, expected):
    shares = split_evenly(Decimal(total), people)
    assert shares == [Decimal(s) for s in expected]
    assert sum(shares) == Decimal(total)


def test_public_api_unchanged():
    assert list(inspect.signature(invoice_totals).parameters) == ["lines", "tax_exempt"]
    assert list(inspect.signature(split_evenly).parameters) == ["total", "people"]
