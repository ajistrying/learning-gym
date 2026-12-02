import inspect
import io
import math
import re
import tokenize

import exercise
from exercise import first_true, isqrt


def code_only(src):
    """The source without comments and strings, so a mention like '# not math.isqrt' is fine."""
    skip = (tokenize.COMMENT, tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING))
    return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip)


def test_no_shortcuts():
    src = code_only(inspect.getsource(exercise))
    # x ** 2 is fine; fractional powers like ** 0.5 or ** (1 / 2) are the float shortcut
    for banned in [r"\bmath\b", r"\bpow\b", r"\bsqrt\b", r"\*\*\s*\(?\s*(\d*\.|1\s*/)"]:
        assert not re.search(banned, src), f"binary search for it instead of {banned!r}"


def test_first_true_basic():
    assert first_true(0, 10, lambda x: x >= 7) == 7
    assert first_true(0, 10, lambda x: True) == 0
    assert first_true(0, 10, lambda x: False) == 11
    assert first_true(5, 5, lambda x: x == 5) == 5
    assert first_true(-10, 10, lambda x: x > -3) == -2


def test_first_true_call_count():
    calls = []

    def pred(x):
        calls.append(x)
        return x >= 123_456_789

    assert first_true(0, 10**12, pred) == 123_456_789
    assert len(calls) <= math.ceil(math.log2(10**12)) + 2
    assert all(0 <= c <= 10**12 for c in calls), "pred must only be called inside [lo, hi]"


def test_isqrt_small():
    for n in range(0, 2000):
        r = isqrt(n)
        assert r * r <= n < (r + 1) * (r + 1), n


def test_isqrt_examples_and_huge():
    assert isqrt(0) == 0 and isqrt(1) == 1 and isqrt(30) == 5 and isqrt(36) == 6
    assert isqrt(10**30) == 10**15
    big = 10**40 + 12345
    assert isqrt(big) == math.isqrt(big)
    edge = (10**20 + 7) ** 2 - 1
    assert isqrt(edge) == 10**20 + 6
