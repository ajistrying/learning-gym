import inspect
import io
import re
import tokenize

import exercise
from exercise import flatten, power, reverse, total


def code_only(src):
    """src with comments and string literals blanked, so the ban scan ignores prose and docstrings."""
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    chars = list(src)
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type in (tokenize.COMMENT, tokenize.STRING, tokenize.FSTRING_MIDDLE):
            for i in range(starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]):
                if chars[i] != "\n":
                    chars[i] = " "
    return "".join(chars)


def test_no_loops_or_shortcuts():
    src = code_only(inspect.getsource(exercise))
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
