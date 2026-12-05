import dataclasses
from decimal import Decimal

import pytest

from exercise import (CurrencyMismatch, InvalidTransition, LineItem, Money, Order, OrderError,
                      OrderStatus)


def eur(text: str) -> Money:
    return Money(Decimal(text))


# ---- Money: a value object ----

def test_money_is_a_value():
    assert Money(Decimal("10")) == Money("10.00") == Money(10)
    assert Money("10").amount == Decimal("10.00") and Money("10").currency == "EUR"
    assert len({Money("1"), Money("1.00"), Money("2")}) == 2
    with pytest.raises(dataclasses.FrozenInstanceError):
        Money("1").amount = Decimal(2)
    assert str(Money("3.5", "USD")) == "3.50 USD"
    assert Money.zero() == Money(0) and Money.zero("USD").currency == "USD"


def test_money_rounds_to_cents_half_up():
    assert Money("0.005").amount == Decimal("0.01")
    assert Money("2.675").amount == Decimal("2.68")  # a float would give 2.67
    assert Money("-0.005").amount == Decimal("-0.01")


@pytest.mark.parametrize("bad", ["abc", "nan", "inf", ""])
def test_money_rejects_non_amounts(bad):
    with pytest.raises(ValueError):
        Money(bad)


def test_money_rejects_floats_and_bad_currency():
    with pytest.raises(TypeError):
        Money(0.1)
    for bad in ["eur", "EURO", "E1R", ""]:
        with pytest.raises(ValueError):
            Money("1", bad)


def test_money_arithmetic():
    assert eur("0.10") + eur("0.20") == eur("0.30")
    assert eur("5") - eur("7.5") == eur("-2.50")
    assert eur("19.99") * 3 == eur("59.97") == 3 * eur("19.99")
    assert eur("10") * Decimal("0.155") == eur("1.55")  # 1.55 exactly, then rounded half up
    assert sum([eur("1"), eur("2")], Money.zero()) == eur("3")
    assert eur("1") < eur("2") <= eur("2") and max(eur("1"), eur("3")) == eur("3")
    with pytest.raises(TypeError):
        eur("1") * 1.5
    with pytest.raises(TypeError):
        eur("1") + 1


def test_money_refuses_to_mix_currencies():
    with pytest.raises(CurrencyMismatch):
        Money("1", "EUR") + Money("1", "USD")
    with pytest.raises(CurrencyMismatch):
        Money("1", "EUR") < Money("1", "USD")
    assert issubclass(CurrencyMismatch, ValueError)


# ---- LineItem: another value object ----

def test_line_item():
    line = LineItem("  ab-1 ", eur("19.99"), 3)
    assert line.sku == "AB-1" and line.total == eur("59.97")
    assert LineItem("x", eur("1")).quantity == 1
    with pytest.raises(dataclasses.FrozenInstanceError):
        line.quantity = 4


@pytest.mark.parametrize("sku,price,qty", [
    ("  ", "1", 1), ("A", "0", 1), ("A", "-1", 1), ("A", "1", 0), ("A", "1", -2), ("A", "1", True),
])
def test_line_item_rejects_invalid(sku, price, qty):
    with pytest.raises(ValueError):
        LineItem(sku, eur(price), qty)


# ---- Order: an entity with a lifecycle ----

def test_order_starts_pending_and_empty():
    o = Order("o1", "c1")
    assert o.status is OrderStatus.PENDING and o.lines == () and o.subtotal == Money.zero()
    assert Order("o2", "c1", currency="USD").subtotal == Money.zero("USD")
    for bad in [("", "c1"), ("o1", "  ")]:
        with pytest.raises(ValueError):
            Order(*bad)


def test_add_line_merges_same_sku():
    o = Order("o1", "c1")
    o.add_line("book", eur("12.50"), 2)
    o.add_line("pen", eur("1.20"))
    o.add_line(" BOOK", eur("12.50"))
    assert o.lines == (LineItem("BOOK", eur("12.50"), 3), LineItem("PEN", eur("1.20"), 1))
    assert o.subtotal == eur("38.70")
    assert o.line_for("pen") == LineItem("PEN", eur("1.20")) and o.line_for("nope") is None
    with pytest.raises(ValueError):
        o.add_line("book", eur("9.99"))  # same sku, different price
    with pytest.raises(CurrencyMismatch):
        o.add_line("mug", Money("5", "USD"))
    assert isinstance(o.lines, tuple)  # nobody can append behind the order's back


def test_remove_line():
    o = Order("o1", "c1")
    o.add_line("a", eur("1"))
    o.add_line("b", eur("2"))
    o.remove_line("A")
    assert [line.sku for line in o.lines] == ["B"]
    with pytest.raises(KeyError):
        o.remove_line("a")


def test_lifecycle():
    o = Order("o1", "c1")
    with pytest.raises(OrderError):
        o.mark_paid()  # empty orders can't be paid
    o.add_line("a", eur("1"))
    o.mark_paid()
    assert o.status is OrderStatus.PAID
    with pytest.raises(OrderError):
        o.add_line("b", eur("1"))
    with pytest.raises(OrderError):
        o.remove_line("a")
    with pytest.raises(InvalidTransition):
        o.cancel()
    o.ship()
    assert o.status is OrderStatus.SHIPPED
    with pytest.raises(InvalidTransition):
        o.mark_paid()


def test_cancelled_is_final():
    o = Order("o1", "c1")
    o.add_line("a", eur("1"))
    o.cancel()
    assert o.status is OrderStatus.CANCELLED
    for step in (o.mark_paid, o.ship, o.cancel):
        with pytest.raises(InvalidTransition):
            step()
    assert issubclass(InvalidTransition, OrderError)


def test_order_equality_is_identity():
    a, b = Order("o1", "c1"), Order("o1", "c1")
    b.add_line("x", eur("1"))
    assert a == b and len({a, b}) == 1
    assert Order("o1", "c1") != Order("o2", "c1")
