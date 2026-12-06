import inspect
import io
import random
import signal
import tokenize
from contextlib import contextmanager

import exercise
from exercise import FenwickTree, count_inversions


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


def merge_count(a):
    """Reference inversion count (merge sort), used only to check answers."""
    if len(a) < 2:
        return 0
    mid = len(a) // 2
    left, right = sorted(a[:mid]), sorted(a[mid:])
    count, j = merge_count(a[:mid]) + merge_count(a[mid:]), 0
    for x in left:  # for each left value, how many right values are strictly smaller
        while j < len(right) and right[j] < x:
            j += 1
        count += j
    return count


def test_no_bisect():
    assert "bisect" not in code_only(inspect.getsource(exercise)), "count inversions with the tree, not bisect.insort"


def test_storage_is_one_indexed_list():
    ft = FenwickTree(5)
    assert type(ft._tree) is list and len(ft._tree) == 6, "store the tree in self._tree, length n + 1"


def test_add_and_prefix_sums():
    ft = FenwickTree(6)
    for i, v in enumerate([3, 2, -1, 6, 5, 4]):
        ft.add(i, v)
    assert [ft.prefix_sum(i) for i in range(7)] == [0, 3, 5, 4, 10, 15, 19]
    ft.add(2, 10)
    ft.add(2, 1)
    assert ft.prefix_sum(3) == 15 and ft.prefix_sum(6) == 30


def test_range_sum():
    ft = FenwickTree(5)
    for i, v in enumerate([1, 2, 3, 4, 5]):
        ft.add(i, v)
    assert ft.range_sum(1, 4) == 9
    assert ft.range_sum(0, 5) == 15
    assert ft.range_sum(3, 3) == 0
    assert ft.range_sum(4, 5) == 5
    one = FenwickTree(1)
    one.add(0, 7)
    assert one.range_sum(0, 1) == 7 and one.prefix_sum(0) == 0


def test_matches_brute_force_randomly():
    rng = random.Random(78)
    for n in (1, 2, 7, 16, 33):
        ft, arr = FenwickTree(n), [0] * n
        for _ in range(200):
            if rng.random() < 0.5:
                i, d = rng.randrange(n), rng.randint(-50, 50)
                ft.add(i, d)
                arr[i] += d
            else:
                lo = rng.randrange(n + 1)
                hi = rng.randrange(lo, n + 1)
                assert ft.range_sum(lo, hi) == sum(arr[lo:hi])


def test_count_inversions_small():
    assert count_inversions([]) == 0
    assert count_inversions([1, 2, 3]) == 0
    assert count_inversions([3, 2, 1]) == 3
    assert count_inversions([2, 4, 1, 3, 5]) == 3
    assert count_inversions([5, 5, 5]) == 0  # equal values are not inversions
    assert count_inversions([10**9, -10**9, 0]) == 2
    rng = random.Random(1)
    for _ in range(50):
        a = [rng.randint(-5, 5) for _ in range(rng.randint(0, 25))]
        assert count_inversions(a) == sum(a[i] > a[j] for i in range(len(a)) for j in range(i + 1, len(a)))


def test_many_updates_and_queries_are_logarithmic():
    rng = random.Random(7)
    n = 100_000
    ft, arr = FenwickTree(n), [0] * n
    ops = [(rng.randrange(n), rng.randint(-100, 100), *sorted((rng.randrange(n + 1), rng.randrange(n + 1))))
           for _ in range(50_000)]
    with time_limit(2, "each add/query should touch O(log n) cells, not O(n)"):
        answers = []
        for i, d, lo, hi in ops:
            ft.add(i, d)
            answers.append(ft.range_sum(lo, hi))
    for i, d, _, _ in ops[:2000]:
        arr[i] += d
    i, d, lo, hi = ops[1999]
    assert answers[1999] == sum(arr[lo:hi])


def test_count_inversions_large():
    rng = random.Random(3)
    a = [rng.randrange(10**9) for _ in range(40_000)]
    with time_limit(2, "count inversions in O(n log n), not by comparing every pair"):
        got = count_inversions(a)
    assert got == merge_count(a)
    b = list(range(40_000, 0, -1))
    with time_limit(2, "count inversions in O(n log n), not by comparing every pair"):
        assert count_inversions(b) == 40_000 * 39_999 // 2
