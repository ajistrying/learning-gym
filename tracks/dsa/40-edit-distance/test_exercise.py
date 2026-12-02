import random
import signal
from contextlib import contextmanager
from functools import cache

from exercise import edit_distance, lcs_length


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: fill the DP table, O(m*n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def ref_edit(a, b):
    @cache
    def go(i, j):
        if i == 0 or j == 0:
            return i + j
        if a[i - 1] == b[j - 1]:
            return go(i - 1, j - 1)
        return 1 + min(go(i - 1, j), go(i, j - 1), go(i - 1, j - 1))
    return go(len(a), len(b))


def ref_lcs(a, b):
    @cache
    def go(i, j):
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return go(i - 1, j - 1) + 1
        return max(go(i - 1, j), go(i, j - 1))
    return go(len(a), len(b))


def test_lcs_examples():
    assert lcs_length("abcde", "ace") == 3
    assert lcs_length("abc", "def") == 0
    assert lcs_length("", "abc") == 0
    assert lcs_length("abc", "abc") == 3
    assert lcs_length("AGGTAB", "GXTXAYB") == 4


def test_edit_examples():
    assert edit_distance("kitten", "sitting") == 3
    assert edit_distance("", "abc") == 3
    assert edit_distance("abc", "") == 3
    assert edit_distance("flaw", "lawn") == 2
    assert edit_distance("same", "same") == 0
    assert edit_distance("kit", "sit") == 1


def test_random_against_reference():
    rng = random.Random(31)
    for _ in range(200):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
        assert lcs_length(a, b) == ref_lcs(a, b), (a, b)
        assert edit_distance(a, b) == ref_edit(a, b), (a, b)


def test_long_strings():
    rng = random.Random(32)
    a = "".join(rng.choice("acgt") for _ in range(600))
    b = "".join(rng.choice("acgt") for _ in range(600))
    with time_limit(2):
        d, l = edit_distance(a, b), lcs_length(a, b)
    assert 0 < d <= 600 and 300 < l < 600
    assert len(a) + len(b) - 2 * l >= d  # delete+insert outside the LCS is one valid edit script
