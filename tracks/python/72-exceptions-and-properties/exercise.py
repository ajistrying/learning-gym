"""Write tests for impl.format_duration and impl.parse_duration (read impl.py for the spec).

1. Examples: a parametrized table of seconds -> text, including the awkward ones.
2. Errors: every way the functions must refuse input, with pytest.raises(..., match=...) so you
   check it's the RIGHT error, not just any ValueError.
3. A property: something that must hold for every input. Check it over thousands of inputs
   (a range plus random values from random.Random(<fixed seed>), so failures are reproducible).

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
"""
import random

import pytest

from impl import format_duration, parse_duration


def test_minutes_and_seconds():
    assert format_duration(90) == "1m30s"


# TODO: more tests.
