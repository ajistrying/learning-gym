"""Write property-based tests (Hypothesis) for impl.py: rle_encode/rle_decode, dedupe, chunk.

Read the docstrings in impl.py: each one states rules that must hold for EVERY input. Turn those
rules into @given tests: round trips, invariants, and comparisons against a simple oracle.
Think about which inputs your strategies actually generate: empty, duplicates, long runs, non-ASCII.

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
(The grader runs Hypothesis derandomized, so the same examples are tried every time.)
"""
from itertools import groupby

import pytest
from hypothesis import assume, example, given
from hypothesis import strategies as st

from impl import chunk, dedupe, rle_decode, rle_encode


@given(st.text())
def test_rle_round_trip(s):
    assert rle_decode(rle_encode(s)) == s


# TODO: more properties. One rule per test; name each after the rule it checks.
