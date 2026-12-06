import random
import signal
from collections import Counter
from contextlib import contextmanager

from exercise import find_anagrams, min_window


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: slide one window with counts, O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_window(s, t):
    need = Counter(t)
    best = ""
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if (not best or j - i < len(best)) and t and not need - Counter(s[i:j]):
                best = s[i:j]
    return best


def brute_anagrams(s, p):
    return [i for i in range(len(s) - len(p) + 1) if p and Counter(s[i:i + len(p)]) == Counter(p)]


def test_min_window_examples():
    assert min_window("ADOBECODEBANC", "ABC") == "BANC"
    assert min_window("a", "a") == "a"
    assert min_window("a", "aa") == ""
    assert min_window("aa", "aa") == "aa"
    assert min_window("abc", "") == ""
    assert min_window("", "a") == ""
    assert min_window("bba", "ab") == "ba"


def test_min_window_ties_take_leftmost():
    assert min_window("abxba", "ab") == "ab"
    assert min_window("cabwefgewcwaefgcf", "cae") == "cwae"


def test_find_anagrams_examples():
    assert find_anagrams("cbaebabacd", "abc") == [0, 6]
    assert find_anagrams("abab", "ab") == [0, 1, 2]
    assert find_anagrams("aaaa", "aa") == [0, 1, 2]
    assert find_anagrams("ab", "abc") == []
    assert find_anagrams("abc", "") == []


def test_random_against_brute_force():
    rng = random.Random(63)
    for _ in range(300):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 12)))
        t = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 4)))
        assert min_window(s, t) == brute_window(s, t), (s, t)
        assert find_anagrams(s, t) == brute_anagrams(s, t), (s, t)


def test_large_inputs():
    half = 50_000
    s = "a" * half + "b" + "a" * (half - 1) + "c"
    with time_limit(1.5):
        assert min_window(s, "bc") == s[half:]
    with time_limit(1.5):
        assert min_window(s, "aab") == "aab"
    rng = random.Random(64)
    p = "".join(rng.choice("abcdefgh") for _ in range(5_000))
    filler = "".join(rng.choice("xyz") for _ in range(100_000))
    s = filler[:40_000] + p + filler[40_000:] + p[::-1]
    with time_limit(1.5):
        assert find_anagrams(s, p) == [40_000, len(s) - len(p)]
