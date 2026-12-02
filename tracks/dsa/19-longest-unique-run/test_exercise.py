import random
import signal
from contextlib import contextmanager

from exercise import longest_unique


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: slide the window instead of restarting")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute(s):
    best = 0
    for i in range(len(s)):
        for j in range(i, len(s) + 1):
            if len(set(s[i:j])) == j - i:
                best = max(best, j - i)
    return best


def test_examples():
    assert longest_unique("abcbde") == 4
    assert longest_unique("aaaa") == 1
    assert longest_unique("") == 0
    assert longest_unique("abba") == 2
    assert longest_unique("dvdf") == 3
    assert longest_unique("x") == 1


def test_random_against_brute_force():
    rng = random.Random(12)
    for _ in range(300):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 15)))
        assert longest_unique(s) == brute(s), s


def test_large_all_distinct_is_linear():
    s = "".join(chr(0x4E00 + i) for i in range(20_000))
    s = s + s + s[:10_000]
    with time_limit(1.5):
        assert longest_unique(s) == 20_000
