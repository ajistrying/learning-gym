import ast
import dataclasses
import inspect

import pytest

import exercise

# ---- characterization: today's checkout text must not change ----

@pytest.mark.parametrize("market,expected", [
    ("us", "Total $12.34 (questions: help@shop.com)"),
    ("uk", "Total £14.80 (questions: help@shop.co.uk)"),
    ("de", "Total 14,68 € (questions: hilfe@shop.de)"),
])
def test_checkout_summary(market, expected):
    assert exercise.checkout_summary(1234, market) == expected


def test_parts():
    assert exercise.format_price(5, "de") == "0,05 €"
    assert exercise.format_price(100000, "us") == "$1000.00"
    assert exercise.price_with_tax(999, "uk") == 1198      # tax is floored to whole cents
    assert exercise.support_email("de") == "hilfe@shop.de"


@pytest.mark.parametrize("call", [
    lambda: exercise.checkout_summary(100, "fr"),
    lambda: exercise.support_email("fr"),
    lambda: exercise.price_with_tax(100, "fr"),
])
def test_unknown_market_raises_key_error(call):
    with pytest.raises(KeyError):
        call()


# ---- structure: one place per market ----

def test_market_dataclass():
    assert dataclasses.is_dataclass(exercise.Market)
    assert [f.name for f in dataclasses.fields(exercise.Market)] == [
        "currency_symbol", "vat_rate", "support_email", "decimal_comma"]
    assert exercise.Market("$", 0, "x@y").decimal_comma is False
    assert all(isinstance(m, exercise.Market) for m in exercise.MARKETS.values())


def test_scattered_tables_are_gone():
    leftovers = {"CURRENCIES", "CURRENCY_SYMBOLS", "VAT_RATES"} & set(vars(exercise))
    assert not leftovers, f"market facts still live outside MARKETS: {sorted(leftovers)}"


@pytest.mark.parametrize("name", ["format_price", "price_with_tax", "support_email", "checkout_summary"])
def test_no_function_compares_against_a_market_code(name):
    tree = ast.parse(inspect.getsource(getattr(exercise, name)))
    hits = [ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.Compare)
            and any(isinstance(c, ast.Constant) and isinstance(c.value, str) for c in [n.left, *n.comparators])]
    assert not hits, f"{name} still switches on a market code: {hits}"


def test_a_market_is_one_entry(monkeypatch):
    monkeypatch.setitem(exercise.MARKETS, "jp", exercise.Market("¥", 10, "help@shop.jp"))
    assert exercise.checkout_summary(1000, "jp") == "Total ¥11.00 (questions: help@shop.jp)"


# ---- new requirement: launch Ireland (EUR, 23% VAT, "€12.30" style, help@shop.ie) ----

def test_ireland():
    assert exercise.checkout_summary(1000, "ie") == "Total €12.30 (questions: help@shop.ie)"
