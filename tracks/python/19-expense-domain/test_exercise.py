import dataclasses
from datetime import date

import pytest

from exercise import (Expense, by_category, format_amount, in_month, parse_amount, parse_month,
                      total)

D = date(2026, 3, 5)


def test_expense_normalises_and_is_frozen():
    e = Expense(1, 1250, "  Food ", D, " lunch ")
    assert (e.category, e.description) == ("food", "lunch")
    with pytest.raises(dataclasses.FrozenInstanceError):
        e.amount = 1
    assert Expense(2, 1, "x", D).description == ""


@pytest.mark.parametrize("amount,category", [(0, "food"), (-5, "food"), (100, "   ")])
def test_expense_rejects_invalid(amount, category):
    with pytest.raises(ValueError):
        Expense(1, amount, category, D)


def test_parse_amount():
    assert parse_amount("12.5") == 1250
    assert parse_amount(" 3 ") == 300
    assert parse_amount("0.01") == 1
    assert parse_amount("0.10") == 10
    for bad in ["abc", "", "0", "-1", "1.005", "nan", "inf"]:
        with pytest.raises(ValueError):
            parse_amount(bad)


def test_format_amount():
    assert format_amount(1250) == "12.50"
    assert format_amount(5) == "0.05"
    assert format_amount(100000) == "1000.00"


def test_parse_month():
    assert parse_month("2026-03") == (2026, 3)
    for bad in ["2026-13", "March", "2026", "2026-1-1"]:
        with pytest.raises(ValueError):
            parse_month(bad)


def test_queries():
    es = [Expense(1, 1000, "food", date(2026, 3, 1)), Expense(2, 250, "bus", date(2026, 3, 9)),
          Expense(3, 500, "food", date(2026, 4, 1))]
    assert total(es) == 1750 and total([]) == 0
    assert by_category(es) == {"bus": 250, "food": 1500}
    assert list(by_category(es)) == ["bus", "food"]
    assert [e.id for e in in_month(es, 2026, 3)] == [1, 2]
    assert in_month(es, 2025, 3) == []
