import random
import signal
from contextlib import contextmanager
from functools import cache

from exercise import can_interleave, first_redundant_cable, max_bookings


@contextmanager
def time_limit(seconds, why):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: {why}")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


class TestProblemA:
    def test_examples(self):
        assert max_bookings([[1, 4], [3, 5], [0, 6], [5, 7], [8, 9], [5, 9]]) == 3
        assert max_bookings([]) == 0
        assert max_bookings([[1, 2], [2, 3], [3, 4]]) == 3   # back-to-back is fine (half-open)
        assert max_bookings([[1, 10], [2, 3], [4, 5]]) == 2  # the long one blocks both short ones
        assert max_bookings([[5, 6], [5, 6], [5, 6]]) == 1

    def test_brute_force_agreement(self):
        rng = random.Random(12)
        for _ in range(200):
            reqs = []
            for _ in range(rng.randint(0, 9)):
                s = rng.randint(0, 15)
                reqs.append([s, s + rng.randint(1, 6)])
            best = 0
            for mask in range(1 << len(reqs)):
                chosen = sorted(r for i, r in enumerate(reqs) if mask >> i & 1)
                if all(a[1] <= b[0] for a, b in zip(chosen, chosen[1:])):
                    best = max(best, len(chosen))
            assert max_bookings(reqs) == best, reqs

    def test_large(self):
        rng = random.Random(13)
        reqs = [[s, s + rng.randint(1, 1000)] for s in (rng.randrange(10**6) for _ in range(100_000))]
        reqs += [[2 * i, 2 * i + 1] for i in range(1000)]  # 1000 tiny disjoint ones near the start
        with time_limit(1, "up to 10^5 requests: aim for O(n log n)"):
            got = max_bookings(reqs)
        assert got >= 1000


class TestProblemB:
    def test_examples(self):
        assert first_redundant_cable(3, [(0, 1), (1, 2), (0, 2)]) == (0, 2)
        assert first_redundant_cable(5, [(0, 1), (1, 2), (3, 4), (2, 0), (1, 3)]) == (2, 0)
        assert first_redundant_cable(4, [(0, 1), (2, 3)]) is None
        assert first_redundant_cable(2, [(0, 1), (1, 0)]) == (1, 0)
        assert first_redundant_cable(1, []) is None
        assert first_redundant_cable(3, [(1, 1)]) == (1, 1)  # a loop on one machine is redundant

    def test_joins_through_other_groups(self):
        cables = [(0, 1), (2, 3), (4, 5), (1, 2), (3, 4), (5, 0), (0, 3)]
        assert first_redundant_cable(6, cables) == (5, 0)

    def test_large(self):
        n = 100_000
        chain = [(i, i + 1) for i in range(n - 1)]
        rng = random.Random(14)
        rng.shuffle(chain)
        with time_limit(1, "up to 10^5 machines and 2*10^5 cables: near O(1) per cable"):
            assert first_redundant_cable(n, chain) is None
            assert first_redundant_cable(n, chain + [(0, n - 1)]) == (0, n - 1)
            star = [(0, i) for i in range(1, n)] + [(n - 2, n - 1)]
            assert first_redundant_cable(n, star) == (n - 2, n - 1)


class TestProblemC:
    def test_examples(self):
        assert can_interleave("aab", "axy", "aaxaby") is True
        assert can_interleave("aab", "axy", "abaaxy") is False
        assert can_interleave("", "", "") is True
        assert can_interleave("abc", "", "abc") is True
        assert can_interleave("", "abc", "acb") is False
        assert can_interleave("ab", "cd", "abc") is False   # lengths must add up

    def test_greedy_is_not_enough(self):
        # taking from `a` whenever it matches fails here; you sometimes have to take from `b` first
        assert can_interleave("ca", "cb", "cbca") is True
        assert can_interleave("aabcc", "dbbca", "aadbbcbcac") is True
        assert can_interleave("aabcc", "dbbca", "aadbbbaccc") is False

    def test_brute_force_agreement(self):
        rng = random.Random(15)
        for _ in range(300):
            a = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
            b = "".join(rng.choice("ab") for _ in range(rng.randint(0, 5)))
            m = list(a + b)
            if rng.random() < 0.5:
                rng.shuffle(m)
            m = "".join(m)

            @cache
            def ok(i, j):
                if i == len(a) and j == len(b):
                    return True
                return (i < len(a) and a[i] == m[i + j] and ok(i + 1, j)) or \
                       (j < len(b) and b[j] == m[i + j] and ok(i, j + 1))
            assert can_interleave(a, b, m) == ok(0, 0), (a, b, m)

    def test_large(self):
        n = 400
        a, b = "a" * n, "a" * (n - 1) + "b"
        with time_limit(1.5, "strings up to 400 characters: exponential branching won't finish"):
            assert can_interleave(a, b, "a" * (2 * n - 1) + "b") is True
            assert can_interleave(a, b, "a" * (2 * n - 2) + "bb") is False
            assert can_interleave(a, "a" * n, "a" * (2 * n - 1) + "c") is False
