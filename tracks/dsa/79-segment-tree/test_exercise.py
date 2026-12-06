import math
import operator
import random
import signal
from contextlib import contextmanager
from functools import reduce

from exercise import SegmentTree

INF = float("inf")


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


class Counted:
    """Wraps a combine function and counts calls, so a scan over the range is caught on small inputs too."""
    def __init__(self, f):
        self.f, self.calls = f, 0

    def __call__(self, a, b):
        self.calls += 1
        return self.f(a, b)


def test_range_sum():
    st = SegmentTree([5, 3, 8, 6, 1, 4], operator.add, 0)
    assert len(st) == 6
    assert st.query(0, 6) == 27
    assert st.query(1, 4) == 17
    assert st.query(2, 3) == 8
    assert st.query(3, 3) == 0  # empty range -> identity


def test_range_min_with_updates():
    st = SegmentTree([5, 3, 8, 6, 1, 4], min, INF)
    assert st.query(0, 6) == 1
    assert st.query(0, 3) == 3
    st.update(4, 9)
    assert st.query(0, 6) == 3
    st.update(1, 10)
    assert st.query(0, 4) == 5 and st.query(3, 6) == 4
    assert st.query(5, 5) == INF


def test_single_element_and_odd_sizes():
    st = SegmentTree([42], max, -INF)
    assert st.query(0, 1) == 42
    st.update(0, 7)
    assert st.query(0, 1) == 7
    for n in (2, 3, 5, 7, 13):
        vals = list(range(n))
        st = SegmentTree(vals, operator.add, 0)
        for lo in range(n + 1):
            for hi in range(lo, n + 1):
                assert st.query(lo, hi) == sum(vals[lo:hi]), (n, lo, hi)


def test_order_is_kept_for_non_commutative_combine():
    words = list("segmenttree")
    st = SegmentTree(words, operator.add, "")  # string concatenation: associative, not commutative
    assert st.query(0, len(words)) == "segmenttree"
    assert st.query(3, 7) == "ment"
    st.update(0, "S")
    assert st.query(0, 4) == "Segm"
    rng = random.Random(5)
    letters = [rng.choice("abcxyz") for _ in range(37)]
    st = SegmentTree(letters, operator.add, "")
    for _ in range(300):
        if rng.random() < 0.3:
            i = rng.randrange(37)
            letters[i] = rng.choice("ABC")
            st.update(i, letters[i])
        lo = rng.randrange(38)
        hi = rng.randrange(lo, 38)
        assert st.query(lo, hi) == "".join(letters[lo:hi])


def test_matches_brute_force_for_gcd():
    rng = random.Random(79)
    vals = [rng.randrange(1, 10_000) * 6 for _ in range(50)]
    st = SegmentTree(vals, math.gcd, 0)
    for _ in range(300):
        if rng.random() < 0.4:
            i = rng.randrange(50)
            vals[i] = rng.randrange(1, 10_000) * 6
            st.update(i, vals[i])
        lo = rng.randrange(51)
        hi = rng.randrange(lo, 51)
        assert st.query(lo, hi) == reduce(math.gcd, vals[lo:hi], 0)


def test_query_and_update_use_log_n_combines():
    n = 1 << 12
    f = Counted(operator.add)
    st = SegmentTree(list(range(n)), f, 0)
    assert f.calls <= 2 * n, "build should be O(n): combine each internal node once"
    f.calls = 0
    st.query(1, n - 1)
    assert f.calls <= 4 * 12 + 4, f"query called combine {f.calls} times: expected O(log n)"
    f.calls = 0
    st.update(n // 2, 0)
    assert f.calls <= 2 * 12 + 4, f"update called combine {f.calls} times: expected O(log n)"


def test_large_mixed_workload():
    rng = random.Random(9)
    n = 100_000
    vals = [rng.randint(-10**6, 10**6) for _ in range(n)]
    ops = []
    for _ in range(40_000):
        lo = rng.randrange(n)
        ops.append((rng.randrange(n), rng.randint(-10**6, 10**6), lo, rng.randrange(lo, n + 1)))
    with time_limit(2, "build in O(n), update and query in O(log n)"):
        sums = SegmentTree(vals, operator.add, 0)
        mins = SegmentTree(vals, min, INF)
        out = []
        for i, v, lo, hi in ops:
            sums.update(i, v)
            mins.update(i, v)
            out.append((sums.query(lo, hi), mins.query(lo, hi)))
    for i, v, _, _ in ops:
        vals[i] = v
    _, _, lo, hi = ops[-1]
    assert out[-1] == (sum(vals[lo:hi]), min(vals[lo:hi], default=INF))
