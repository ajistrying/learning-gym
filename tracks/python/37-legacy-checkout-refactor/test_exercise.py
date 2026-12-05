from decimal import Decimal

import pytest

import legacy
from domain import LineItem, Money
from exercise import (COUPONS, TAX_RATES, CheckoutSummary, bulk_any, format_receipt,
                      order_from_cart, price_cart, rules_for, shipping_for, tax_rate)
from pricing import Discount, PricingEngine


def eur(text: str) -> Money:
    return Money(Decimal(text))


def cart(*items):
    return [{"sku": sku, "price": price, "qty": qty} for sku, price, qty in items]


def run_legacy(capsys, *args):
    result = legacy.checkout(*args)
    lines = capsys.readouterr().out.splitlines()
    return result, "\n".join(line for line in lines if not line.startswith("warning:"))


# ---- characterization: the new code does what the old code did ----

CASES = [
    (cart(("book", 19.99, 3), ("pen", 1.2, 1)), "SAVE10", "DE"),
    (cart(("mug", 8.5, 2)), None, "US"),
    (cart(("mug", 8.5, 2)), "WELCOME5", "DE"),  # under 20: coupon doesn't apply
    (cart(("chair", 120.0, 1)), None, "DE"),  # free shipping
    (cart(("chair", 120.0, 1)), "WELCOME5", "US"),
    (cart(("card", 2.5, 2)), "BOGUS", "DE"),  # unknown coupons are ignored
    (cart(("pen", 1.2, 10)), "SAVE10", "DE"),  # bulk and coupon stack
]


@pytest.mark.parametrize("items,code,region", CASES)
def test_same_numbers_as_legacy(capsys, items, code, region):
    old, _ = run_legacy(capsys, items, code, region)
    new = price_cart(items, code, region)
    assert {k: Money(str(v)) for k, v in old.items()} == {
        "subtotal": new.subtotal, "discount": new.discount, "shipping": new.shipping,
        "tax": new.tax, "total": new.total}


@pytest.mark.parametrize("items,code,region", CASES)
def test_same_receipt_as_legacy(capsys, items, code, region):
    _, printed = run_legacy(capsys, items, code, region)
    assert format_receipt(price_cart(items, code, region)) == printed


def test_pricing_is_pure_now(capsys):
    price_cart(cart(("card", 2.5, 2)), "BOGUS", "DE")
    assert capsys.readouterr().out == ""  # calculating no longer prints


# ---- a legacy bug, fixed on purpose and pinned by a test ----

def test_receipt_adds_up_unlike_legacy(capsys):
    items = cart(("mug", 8.5, 3))
    old, _ = run_legacy(capsys, items, "WELCOME5", "DE")
    shown = Decimal(str(old["subtotal"])) - Decimal(str(old["discount"])) + Decimal(str(old["shipping"])) \
        + Decimal(str(old["tax"]))
    assert Decimal(str(old["total"])) != shown  # legacy: 28.77, but its lines add up to 28.76
    new = price_cart(items, "WELCOME5", "DE")
    assert new.total == new.subtotal - new.discount + new.shipping + new.tax == eur("28.76")


# ---- the pieces ----

def test_order_from_cart_avoids_float_errors():
    order = order_from_cart(cart(("book", 19.99, 3), ("pen", 1.2, 1)))
    assert order.lines == (LineItem("BOOK", eur("19.99"), 3), LineItem("PEN", eur("1.20"), 1))


def test_bulk_any_is_a_new_rule_for_the_old_engine():
    order = order_from_cart(cart(("book", 19.99, 3), ("pen", 1.2, 1), ("cup", 2.5, 4)))
    assert bulk_any(3, 5)(order) == Discount("bulk", eur("3.00") + eur("0.50"))  # rounded per line
    assert bulk_any(5, 5)(order) is None
    assert PricingEngine([bulk_any(3, 5)]).quote(order).total == eur("67.67")  # 71.17 - 3.50


def test_coupons_are_data():
    assert set(COUPONS) == {"SAVE10", "WELCOME5"}
    order = order_from_cart(cart(("chair", 120.0, 1)))
    assert [r(order) for r in rules_for("SAVE10")] == [None, Discount("SAVE10", eur("12.00"))]
    assert [r(order) for r in rules_for("WELCOME5")][1] == Discount("WELCOME5", eur("5"))
    assert len(rules_for(None)) == len(rules_for("BOGUS")) == 1


def test_shipping():
    assert shipping_for(eur("49.99")) == eur("4.95")
    assert shipping_for(eur("50")) == Money.zero()


# ---- the new requirement: tax by region ----

def test_tax_rates():
    assert TAX_RATES == {"DE": Decimal("0.19"), "NL": Decimal("0.21"), "FR": Decimal("0.20"),
                         "US": Decimal("0")}
    assert tax_rate("NL") == Decimal("0.21")
    with pytest.raises(ValueError):
        tax_rate("XX")


def test_new_regions():
    items = cart(("mug", 8.5, 2))  # 17.00 + 4.95 shipping = 21.95 taxable
    assert price_cart(items, None, "NL").tax == eur("4.61")
    assert price_cart(items, None, "FR").tax == eur("4.39")
    s = price_cart(items, None, "NL")
    assert s == CheckoutSummary("NL", eur("17"), Money.zero(), eur("4.95"), eur("4.61"))
    assert format_receipt(s) == (
        "Subtotal     17.00\n"
        "Shipping      4.95\n"
        "Tax (NL)      4.61\n"
        "Total        26.56"
    )


def test_unknown_region_is_rejected_not_silently_untaxed(capsys):
    items = cart(("mug", 8.5, 2))
    assert run_legacy(capsys, items, None, "XX")[0]["tax"] == 0  # the old, wrong behaviour
    with pytest.raises(ValueError):
        price_cart(items, None, "XX")
