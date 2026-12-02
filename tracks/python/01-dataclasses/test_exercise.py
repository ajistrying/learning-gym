import dataclasses

import pytest

from exercise import LineItem, Money, Order


def test_money_is_immutable_and_hashable():
    m = Money(100, "EUR")
    with pytest.raises(dataclasses.FrozenInstanceError):
        m.amount = 5
    assert {m, Money(100, "EUR")} == {m}


def test_money_add():
    assert Money(100, "EUR") + Money(50, "EUR") == Money(150, "EUR")
    with pytest.raises(ValueError):
        Money(1, "EUR") + Money(1, "USD")


def test_line_item_total():
    assert LineItem("a", Money(250, "EUR"), 3).total() == Money(750, "EUR")
    assert LineItem("a", Money(250, "EUR")).qty == 1


def test_order_defaults_are_not_shared():
    a, b = Order("1"), Order("2")
    a.items.append(LineItem("x", Money(1, "EUR")))
    assert b.items == []


def test_order_total():
    o = Order("1", [LineItem("x", Money(100, "EUR"), 2), LineItem("y", Money(5, "EUR"))])
    assert o.total() == Money(205, "EUR")
    with pytest.raises(ValueError):
        Order("2").total()
