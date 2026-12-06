"""A brittle test suite for impl.Checkout. It passes today. Refactor it until it is a good one.

What is wrong with it: it patches private methods, asserts on the order of internal calls, reads
private attributes, patches a standard-library class, repeats the same setup everywhere, and
leaves real rules (rounding, coupon case, bad quantities) untested.

impl_refactored.py is a teammate's refactor with identical behaviour. This suite breaks on it,
which is the problem in one sentence: the tests know HOW the code works instead of WHAT it does.

Rewrite the suite so it tests behaviour only, through Checkout(...).price(...) and the Receipt it
returns, with a small hand-written fake for TaxRates. `gym check` runs your suite against impl.py
AND impl_refactored.py (both must pass) and against planted buggy variants (each must fail).
"""
from decimal import Decimal
from unittest.mock import MagicMock, call, patch

import pytest

import impl
from impl import Checkout, Item


def test_price_calls_helpers_in_order():
    checkout = Checkout(MagicMock())
    manager = MagicMock()
    with patch.object(Checkout, "_subtotal", return_value=1000) as sub, \
         patch.object(Checkout, "_discount", return_value=100) as disc, \
         patch.object(Checkout, "_tax", return_value=72) as tax:
        manager.attach_mock(sub, "sub")
        manager.attach_mock(disc, "disc")
        manager.attach_mock(tax, "tax")
        receipt = checkout.price([Item("A", 1000)], region="CA", coupon="SAVE10")
    assert manager.mock_calls == [call.sub([Item("A", 1000)]), call.disc(1000, "SAVE10"), call.tax(900, "CA")]
    assert receipt.total == 972


def test_subtotal():
    rates = MagicMock()
    checkout = Checkout(rates)
    assert checkout._subtotal([Item("A", 250, 2), Item("B", 100)]) == 600


def test_save10_discount():
    rates = MagicMock()
    checkout = Checkout(rates)
    assert checkout._discount(1000, "SAVE10") == 100


def test_flat500_discount():
    rates = MagicMock()
    checkout = Checkout(rates)
    assert checkout._discount(1000, "FLAT500") == 500


def test_unknown_coupon():
    rates = MagicMock()
    checkout = Checkout(rates)
    with pytest.raises(ValueError):
        checkout._discount(1000, "BOGUS")


def test_tax_asks_the_rate_service():
    rates = MagicMock()
    rates.rate_for.return_value = Decimal("0.10")
    checkout = Checkout(rates)
    assert checkout._tax(1000, "CA") == 100
    rates.rate_for.assert_called_once_with("CA")
    assert checkout._tax_rates is rates


def test_tax_is_computed_with_decimal():
    rates = MagicMock()
    rates.rate_for.return_value = Decimal("0.10")
    with patch("impl.Decimal", wraps=Decimal) as dec:
        Checkout(rates).price([Item("A", 1000)], region="CA")
    dec.assert_any_call(1000)
