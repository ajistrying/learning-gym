import textwrap

import pytest

from impl import render_report


def snap(text: str) -> str:
    """Expected output written as an indented triple-quoted string: strip the indent and first newline."""
    return textwrap.dedent(text).lstrip("\n")


def test_single_paid_order():
    orders = [{"customer": "acme corp", "amount": 1234.5}]
    assert render_report(orders) == snap("""
        Sales report
        ============
        Customer                  Amount   Share
        ----------------------------------------
        Acme Corp               1,234.50  100.0%
        ----------------------------------------
        TOTAL                   1,234.50
        """)


def test_representative_mixed_report():
    # Grouping ignores case and spaces, refunds subtract, pending is only counted,
    # and "cancelled" is treated as paid (looks like a bug: pinned, not fixed).
    orders = [
        {"customer": "acme corp", "amount": 1234.5},
        {"customer": "ACME Corp ", "amount": 19.99},
        {"customer": "bolt ltd", "amount": 250.0, "status": "refunded"},
        {"customer": "bolt ltd", "amount": 600.0},
        {"customer": "zed", "amount": 99.99, "status": "pending"},
        {"customer": "cara", "amount": 5.0, "status": "cancelled"},
    ]
    assert render_report(orders, title="Q3") == snap("""
        Q3
        ==
        Customer                  Amount   Share
        ----------------------------------------
        Acme Corp               1,254.49   77.9%
        Bolt Ltd                  350.00   21.7%
        Cara                        5.00    0.3%
        ----------------------------------------
        TOTAL                   1,609.49
        Pending orders: 1
        """)


@pytest.mark.parametrize(("orders", "expected"), [
    ([], "Sales report\n============\n(no sales)\n"),
    ([{"customer": "x", "amount": 5, "status": "refunded"}, {"customer": "x", "amount": 5}],
     "Sales report\n============\n(no sales)\n"),
    ([{"customer": "x", "amount": 5, "status": "pending"}],
     "Sales report\n============\n(no sales)\nPending orders: 1\n"),
], ids=["empty", "nets-to-zero", "only-pending"])
def test_nothing_to_report(orders, expected):
    assert render_report(orders) == expected


def test_ties_sort_by_name_and_long_names_are_truncated():
    orders = [
        {"customer": "zulu", "amount": 10},
        {"customer": "alpha", "amount": 10},
        {"customer": "a" * 20, "amount": 1},
        {"customer": "b" * 21, "amount": 2},
    ]
    assert render_report(orders) == snap("""
        Sales report
        ============
        Customer                  Amount   Share
        ----------------------------------------
        Alpha                      10.00   43.5%
        Zulu                       10.00   43.5%
        Bbbbbbbbbbbbbbbbbbb~        2.00    8.7%
        Aaaaaaaaaaaaaaaaaaaa        1.00    4.3%
        ----------------------------------------
        TOTAL                      23.00
        """)


def test_negative_grand_total_shows_no_share():
    orders = [{"customer": "a", "amount": 10}, {"customer": "b", "amount": 30, "status": "refunded"}]
    assert render_report(orders) == snap("""
        Sales report
        ============
        Customer                  Amount   Share
        ----------------------------------------
        A                          10.00     n/a
        B                         -30.00     n/a
        ----------------------------------------
        TOTAL                     -20.00
        """)
