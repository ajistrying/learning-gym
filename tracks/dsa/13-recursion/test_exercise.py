import inspect
import re

import exercise
from exercise import flatten, power, reverse, total


def test_no_loops_or_shortcuts():
    src = inspect.getsource(exercise)
    for banned in [r"\bfor\b", r"\bwhile\b", r"\bsum\(", r"\breversed\(", r"\*\*", r"\bpow\(", r"::-1"]:
        assert not re.search(banned, src), f"solve it with recursion, not {banned!r}"


def test_total():
    assert total([]) == 0
    assert total([3, 1, 4]) == 8
    assert total([-5]) == -5
    assert total(list(range(500))) == 124750


def test_reverse():
    assert reverse("") == ""
    assert reverse("a") == "a"
    assert reverse("stressed") == "desserts"
    s = "abc" * 160
    assert reverse(s) == s[::-1]


def test_power():
    assert power(2, 0) == 1
    assert power(2, 10) == 1024
    assert power(3, 7) == 2187
    assert power(-2, 3) == -8
    assert power(0, 0) == 1
    assert power(2, 10_000) == 2**10_000  # depth must be ~log2(n), not n


def test_flatten():
    assert flatten([]) == []
    assert flatten([1, [2, [3, []], 4]]) == [1, 2, 3, 4]
    assert flatten([[[["deep"]]], "x"]) == ["deep", "x"]
    assert flatten([[], [[]], 5]) == [5]
