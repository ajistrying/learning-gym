import copy
import inspect

import pytest

import exercise

# ---- characterization tests ----
# Written *before* touching the code: run the legacy function, paste what it printed. They pin
# today's behaviour (quirks included), so they pass on the legacy stub and must keep passing.

ORDERS = {
    "gold_de": {"customer": "Ada", "tier": "gold", "country": "DE", "items": [
        {"name": "Mechanical keyboard", "price": 12999, "qty": 1},
        {"name": "USB-C cable", "price": 899, "qty": 12},
        {"name": "Sticker", "price": 150, "qty": 0}]},
    "silver_us_small": {"customer": "Grace", "tier": "silver", "country": "US", "items": [
        {"name": "Notebook", "price": 450, "qty": 3}]},
    "silver_fr": {"customer": "Linus", "tier": "silver", "country": "FR", "items": [
        {"name": "Extremely long product name here", "price": 2500, "qty": 4}]},
    "regular_jp": {"customer": "Yukihiro", "tier": "regular", "country": "JP", "items": [
        {"name": "Pen", "price": 5, "qty": 10}]},
}

EXPECTED = {
    "gold_de": """\
INVOICE for Ada
====================================
Mechanical keyboard    1      129.99
USB-C cable           12      102.49
------------------------------------
Subtotal                      232.48
Discount                      -23.24
Shipping                        FREE
VAT 19%                        39.75
====================================
TOTAL                         248.99
""",
    "silver_us_small": """\
INVOICE for Grace
====================================
Notebook               3       13.50
------------------------------------
Subtotal                       13.50
Shipping                        7.99
====================================
TOTAL                          21.49
""",
    "silver_fr": """\
INVOICE for Linus
====================================
Extremely long produ   4      100.00
------------------------------------
Subtotal                      100.00
Discount                       -5.00
Shipping                       12.99
VAT 20%                        19.00
====================================
TOTAL                         126.99
""",
    "regular_jp": """\
INVOICE for Yukihiro
====================================
Pen                   10        0.48
------------------------------------
Subtotal                        0.48
Shipping                       24.99
====================================
TOTAL                          25.47
""",
}


@pytest.mark.parametrize("name", ORDERS)
def test_output_is_unchanged(name):
    order = ORDERS[name]
    before = copy.deepcopy(order)
    assert exercise.generate_invoice(order) == EXPECTED[name]
    assert order == before, "generating an invoice must not modify the order"


# ---- structure: the refactoring itself ----

def own_functions():
    return [f for _, f in inspect.getmembers(exercise, inspect.isfunction) if f.__module__ == exercise.__name__]


def test_extracted_functions_exist():
    names = {f.__name__ for f in own_functions()}
    missing = {"format_money", "line_amount", "tier_discount", "shipping_cost", "vat_rate"} - names
    assert not missing, f"extract these functions: {sorted(missing)}"


def test_every_function_is_short():
    def size(f):  # non-blank lines, including the `def` line
        return sum(1 for line in inspect.getsource(f).splitlines() if line.strip())
    too_long = {f.__name__: n for f in own_functions() if (n := size(f)) > 15}
    assert not too_long, f"functions longer than 15 non-blank lines: {too_long}"


def test_format_money():
    assert exercise.format_money(0) == "0.00"
    assert exercise.format_money(5) == "0.05"
    assert exercise.format_money(123456) == "1234.56"


def test_line_amount_applies_bulk_discount_from_ten():
    assert exercise.line_amount(899, 9) == 8091
    assert exercise.line_amount(899, 10) == 8541   # 8990 - 449 (floored 5%)


def test_tier_discount():
    assert exercise.tier_discount(23248, "gold") == 2324
    assert exercise.tier_discount(4999, "silver") == 0
    assert exercise.tier_discount(5000, "silver") == 250
    assert exercise.tier_discount(99999, "regular") == 0


@pytest.mark.parametrize("net,country,expected", [
    (4999, "US", 799), (5000, "US", 0),
    (9999, "NL", 1299), (10000, "DE", 0),
    (10**6, "JP", 2499),
])
def test_shipping_cost(net, country, expected):
    assert exercise.shipping_cost(net, country) == expected


def test_vat_rate():
    assert [exercise.vat_rate(c) for c in ["DE", "FR", "NL", "US", "JP"]] == [19, 20, 21, 0, 0]
