from decimal import Decimal

import pytest

from impl import Checkout, Item, Receipt


class FakeTaxRates:
    """A fake we own: a dict of rates. No mock needed for a collaborator we only read from."""

    def __init__(self, **rates: str):
        self.rates = {region: Decimal(rate) for region, rate in rates.items()}

    def rate_for(self, region: str) -> Decimal:
        return self.rates[region]


@pytest.fixture
def checkout():
    return Checkout(FakeTaxRates(CA="0.0825", NOTAX="0", TEN="0.10"))


def test_subtotal_sums_lines_and_tax_is_added(checkout):
    receipt = checkout.price([Item("A", 250, qty=2), Item("B", 100)], region="TEN")
    assert receipt == Receipt(subtotal=600, discount=0, tax=60, total=660)


def test_empty_cart_is_all_zeros(checkout):
    assert checkout.price([], region="CA") == Receipt(0, 0, 0, 0)


@pytest.mark.parametrize("qty", [0, -1])
def test_bad_quantity_is_rejected(checkout, qty):
    with pytest.raises(ValueError):
        checkout.price([Item("A", 100, qty=qty)], region="CA")


@pytest.mark.parametrize(("subtotal", "coupon", "discount"), [
    (1009, "SAVE10", 100),   # rounded down, never up
    (1009, "save10", 100),   # case-insensitive
    (2000, "FLAT500", 500),
    (300, "flat500", 300),   # never more than the subtotal
])
def test_coupons(checkout, subtotal, coupon, discount):
    receipt = checkout.price([Item("A", subtotal)], region="NOTAX", coupon=coupon)
    assert (receipt.discount, receipt.total) == (discount, subtotal - discount)


def test_unknown_coupon_is_rejected(checkout):
    with pytest.raises(ValueError, match="unknown coupon"):
        checkout.price([Item("A", 1000)], region="CA", coupon="BOGUS")


def test_tax_is_on_the_discounted_amount_and_rounds_half_up(checkout):
    # 1000 - 500 = 500 taxable; 500 * 0.0825 = 41.25 -> 41.  1000 * 0.0825 = 82.5 -> 83 (half up).
    assert checkout.price([Item("A", 1000)], region="CA", coupon="FLAT500") == Receipt(1000, 500, 41, 541)
    assert checkout.price([Item("A", 1000)], region="CA") == Receipt(1000, 0, 83, 1083)
