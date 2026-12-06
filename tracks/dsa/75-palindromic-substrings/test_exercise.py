import random
import signal
from contextlib import contextmanager
from functools import cache

from exercise import count_palindromes, longest_palindrome, min_palindrome_cuts


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: checking every substring is O(n^3); expand around centers / reuse a table")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def is_pal(t):
    return t == t[::-1]


def brute_longest_len(s):
    return max((j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if is_pal(s[i:j])), default=0)


def brute_count(s):
    return sum(is_pal(s[i:j]) for i in range(len(s)) for j in range(i + 1, len(s) + 1))


def brute_cuts(s):
    @cache
    def go(i):  # fewest pieces for s[i:]
        if i == len(s):
            return 0
        return min(1 + go(j) for j in range(i + 1, len(s) + 1) if is_pal(s[i:j]))
    return max(go(0) - 1, 0)


def check_longest(s, want_len):
    got = longest_palindrome(s)
    assert isinstance(got, str)
    assert len(got) == want_len, (s, got)
    assert is_pal(got) and got in s, (s, got)


def test_longest_examples():
    check_longest("babad", 3)  # "bab" or "aba"
    check_longest("cbbd", 2)  # even length: "bb"
    check_longest("a", 1)
    check_longest("", 0)
    check_longest("forgeeksskeegfor", 10)
    check_longest("abcde", 1)
    assert longest_palindrome("racecar") == "racecar"


def test_count_examples():
    assert count_palindromes("abc") == 3
    assert count_palindromes("aaa") == 6  # a, a, a, aa, aa, aaa: counted by position
    assert count_palindromes("") == 0
    assert count_palindromes("abba") == 6


def test_min_cuts_examples():
    assert min_palindrome_cuts("aab") == 1  # aa | b
    assert min_palindrome_cuts("a") == 0
    assert min_palindrome_cuts("") == 0
    assert min_palindrome_cuts("ab") == 1
    assert min_palindrome_cuts("racecar") == 0
    assert min_palindrome_cuts("abcbm") == 2  # a | bcb | m
    assert min_palindrome_cuts("cabababcbc") == 3


def test_random_against_brute():
    rng = random.Random(75)
    for _ in range(300):
        s = "".join(rng.choice("ab" if rng.random() < 0.7 else "abc") for _ in range(rng.randint(0, 14)))
        check_longest(s, brute_longest_len(s))
        assert count_palindromes(s) == brute_count(s), s
        assert min_palindrome_cuts(s) == brute_cuts(s), s


def test_long_strings():
    rng = random.Random(7575)
    s = "".join(rng.choice("abc") for _ in range(4000))
    planted = s[:1500] + "xyzzyx" * 1 + "q" * 1 + "xyzzyx"[::-1] + s[1500:]
    with time_limit(1.5):
        got = longest_palindrome(planted)
        assert count_palindromes("a" * 1000) == 1000 * 1001 // 2
        n = count_palindromes(s)
    assert len(got) >= 13 and is_pal(got)
    assert n > 4000


def test_min_cuts_long():
    rng = random.Random(7576)
    s = "".join(rng.choice("ab") for _ in range(500))
    with time_limit(1.5):
        got = min_palindrome_cuts(s)
        assert min_palindrome_cuts("a" * 500) == 0
        assert min_palindrome_cuts("ab" * 250) == 1  # "a" + "bababa...b"
    assert 0 < got < 250
