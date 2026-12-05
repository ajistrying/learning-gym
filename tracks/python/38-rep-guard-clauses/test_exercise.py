import ast
import inspect
import textwrap
from datetime import date

import pytest

import exercise

TODAY = date(2026, 3, 31)


def order(**overrides):
    base = {"status": "paid", "paid_on": date(2026, 3, 15), "amount": 4999,
            "items_returned": True, "customer_tier": "standard"}
    return base | overrides


# ---- characterization: today's decisions must not change ----

@pytest.mark.parametrize("overrides,expected", [
    ({}, "approved: full"),
    ({"items_returned": False}, "approved: partial"),
    ({"items_returned": False, "customer_tier": "vip"}, "approved: full"),
    ({"paid_on": date(2026, 3, 1)}, "approved: full"),            # exactly 30 days: still open
    ({"paid_on": date(2026, 2, 28)}, "denied: window closed"),    # 31 days
    ({"amount": 0}, "denied: nothing to refund"),
    ({"status": "refunded"}, "denied: already refunded"),
    ({"status": "pending"}, "denied: not paid"),
    ({"status": "refunded", "amount": 0}, "denied: already refunded"),
    ({"paid_on": date(2026, 1, 1), "amount": 0}, "denied: window closed"),  # window is checked first
])
def test_decisions_unchanged(overrides, expected):
    assert exercise.refund_decision(order(**overrides), TODAY) == expected


# ---- structure: guard clauses instead of nesting ----

def _tree():
    return ast.parse(textwrap.dedent(inspect.getsource(exercise.refund_decision)))


def test_no_if_nested_inside_another_if():
    nested = []
    for outer in ast.walk(_tree()):
        if isinstance(outer, ast.If):
            for child in outer.body + outer.orelse:
                nested += [n.lineno for n in ast.walk(child) if isinstance(n, ast.If)]
    assert not nested, f"`if` nested inside another if/elif/else (relative lines {nested}): use guard clauses"


def test_no_else_branches():
    with_else = [n.lineno for n in ast.walk(_tree()) if isinstance(n, ast.If) and n.orelse]
    assert not with_else, "after a `return`, an `else` is noise: drop it"


# ---- new requirement: easy once the rules are flat ----

def test_chargeback_is_denied():
    assert exercise.refund_decision(order(chargeback=True), TODAY) == "denied: chargeback"


def test_chargeback_on_an_already_refunded_order_reports_the_refund():
    assert exercise.refund_decision(order(status="refunded", chargeback=True), TODAY) == "denied: already refunded"


def test_chargeback_beats_the_window_check():
    assert exercise.refund_decision(order(chargeback=True, paid_on=date(2025, 1, 1)), TODAY) == "denied: chargeback"
