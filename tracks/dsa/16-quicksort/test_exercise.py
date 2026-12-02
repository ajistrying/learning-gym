import inspect
import io
import math
import random
import re
import tokenize

import exercise
from exercise import partition, quicksort


class Key:
    count = 0
    budget = None

    def __init__(self, v):
        self.v = v

    def _tick(self):
        Key.count += 1
        if Key.budget is not None and Key.count > Key.budget:
            raise AssertionError(f"more than {Key.budget} comparisons: bad pivots make quicksort O(n^2)")

    def __lt__(self, o):
        self._tick()
        return self.v < o.v

    def __le__(self, o):
        self._tick()
        return self.v <= o.v

    def __gt__(self, o):
        self._tick()
        return self.v > o.v

    def __ge__(self, o):
        self._tick()
        return self.v >= o.v


def code_only(src):
    """The source without comments and strings, so a mention like '# unlike sorted()' is fine."""
    skip = (tokenize.COMMENT, tokenize.STRING, getattr(tokenize, "FSTRING_MIDDLE", tokenize.STRING))
    return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in skip)


def test_no_builtin_sorting():
    src = code_only(inspect.getsource(exercise))
    for banned in [r"\bsorted\b", r"\.\s*sort\b", r"\bheapq\b"]:
        assert not re.search(banned, src), f"implement it yourself: no {banned!r}"


def test_partition_example():
    a = [7, 2, 9, 1, 4]
    p = partition(a, 0, 4)
    assert p == 2 and a == [2, 1, 4, 7, 9]


def test_partition_subrange_only():
    a = [100, 5, 3, 8, 4, -100]
    p = partition(a, 1, 4)
    assert a[0] == 100 and a[5] == -100
    assert a[p] == 4 and p == 2
    assert all(x < 4 for x in a[1:p]) and all(x >= 4 for x in a[p + 1:5])


def test_small_cases():
    for data in ([], [1], [2, 1], [3, 3, 3], [5, 2, 4, 1, 3], [0, -1, 5, -1, 2, 2]):
        a = list(data)
        random.seed(0)
        assert quicksort(a) is None
        assert a == sorted(data)


def test_random_lists():
    rng = random.Random(3)
    random.seed(3)
    for _ in range(50):
        data = [rng.randint(-20, 20) for _ in range(rng.randint(0, 60))]
        a = list(data)
        quicksort(a)
        assert a == sorted(data)


def run_with_budget(values):
    n = len(values)
    a = [Key(v) for v in values]
    random.seed(12345)
    Key.count, Key.budget = 0, int(3 * n * math.log2(n))
    quicksort(a)
    Key.budget = None
    assert [k.v for k in a] == sorted(values)


def test_sorted_input_is_not_quadratic():
    run_with_budget(list(range(3000)))


def test_reverse_sorted_input_is_not_quadratic():
    run_with_budget(list(range(3000, 0, -1)))


def test_random_large_input():
    rng = random.Random(4)
    run_with_budget([rng.randint(0, 10**6) for _ in range(5000)])
