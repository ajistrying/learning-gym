import inspect
import io
import math
import random
import re
import tokenize

import exercise
from exercise import merge, merge_sort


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


class Key:
    """Compares by .v only and counts comparisons; fails fast if over budget."""
    count = 0
    budget = None

    def __init__(self, v, tag=None):
        self.v, self.tag = v, tag

    def _tick(self):
        Key.count += 1
        if Key.budget is not None and Key.count > Key.budget:
            raise AssertionError(f"more than {Key.budget} comparisons: is it really O(n log n)?")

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


def test_no_builtin_sorting():
    src = code_only(inspect.getsource(exercise))
    for banned in [r"\bsorted\(", r"\.sort\(", r"heapq"]:
        assert not re.search(banned, src), f"implement it yourself: no {banned!r}"


def test_merge():
    assert merge([1, 4], [2, 3, 5]) == [1, 2, 3, 4, 5]
    assert merge([], [1]) == [1] and merge([1], []) == [1] and merge([], []) == []
    assert merge([1, 1], [1]) == [1, 1, 1]


def test_merge_ties_take_left_first():
    a, b = [Key(1, "a")], [Key(1, "b")]
    assert [k.tag for k in merge(a, b)] == ["a", "b"]


def test_merge_sort_small_cases():
    assert merge_sort([]) == []
    assert merge_sort([7]) == [7]
    assert merge_sort([5, 2, 4, 1, 3]) == [1, 2, 3, 4, 5]
    assert merge_sort([3, -1, 3, 0, -1]) == [-1, -1, 0, 3, 3]
    assert merge_sort(list("banana")) == list("aaabnn")


def test_does_not_mutate_input():
    data = [3, 1, 2]
    out = merge_sort(data)
    assert data == [3, 1, 2] and out == [1, 2, 3] and out is not data


def test_stable():
    rng = random.Random(1)
    items = [Key(rng.randint(0, 5), i) for i in range(300)]
    out = merge_sort(items)
    assert [k.v for k in out] == sorted(k.v for k in items)
    for x, y in zip(out, out[1:]):
        if x.v == y.v:
            assert x.tag < y.tag, "equal items changed order: not stable"


def test_comparison_budget_on_large_input():
    rng = random.Random(2)
    n = 8192
    values = [rng.randint(0, 10**6) for _ in range(n)]
    Key.count, Key.budget = 0, int(1.1 * n * math.log2(n))
    out = merge_sort([Key(v) for v in values])
    Key.budget = None
    assert [k.v for k in out] == sorted(values)
