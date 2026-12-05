"""Write pytest tests for `impl.ticket_price` (read impl.py for the spec).

Cover every price band, both sides of every boundary, the student flag (where it applies
and where it doesn't), and the ages that must be rejected. Use @pytest.mark.parametrize so
one test function covers a whole table of cases.

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
"""
import pytest

from impl import ticket_price


def test_adult_pays_full_price():
    assert ticket_price(30) == 1400


# TODO: more tests. Hint: a parametrized table of (age, expected) pairs.
