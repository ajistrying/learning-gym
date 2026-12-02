import inspect
import io
import math
import random
import tokenize

import exercise
from exercise import binary_search, first_last, lower_bound, search_rotated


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


class Probe:
    """Read-only sequence that counts reads and fails once over budget."""
    def __init__(self, data, budget=None):
        self._data, self.reads = list(data), 0
        self.budget = budget if budget is not None else 3 * math.ceil(math.log2(len(self._data) + 1)) + 6

    def __len__(self):
        return len(self._data)

    def __getitem__(self, i):
        if not isinstance(i, int):
            raise TypeError("only integer indexing is allowed")
        self.reads += 1
        if self.reads > self.budget:
            raise AssertionError(f"read more than {self.budget} elements: that is not binary search")
        return self._data[i]


def test_no_bisect():
    assert "bisect" not in code_only(inspect.getsource(exercise)), "write the search yourself: no bisect"


def test_binary_search_small():
    data = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    for i, x in enumerate(data):
        assert binary_search(Probe(data), x) == i
    for x in (1, 3, 100):
        assert binary_search(Probe(data), x) == -1
    assert binary_search(Probe([]), 5) == -1
    assert binary_search(Probe([5]), 5) == 0


def test_lower_bound():
    data = [1, 3, 3, 3, 7]
    assert [lower_bound(Probe(data), t) for t in (0, 1, 2, 3, 4, 7, 8)] == [0, 0, 1, 1, 4, 4, 5]
    assert lower_bound(Probe([]), 1) == 0


def test_first_last():
    data = [1, 2, 2, 2, 2, 3, 9, 9]
    assert first_last(Probe(data), 2) == (1, 4)
    assert first_last(Probe(data), 9) == (6, 7)
    assert first_last(Probe(data), 1) == (0, 0)
    assert first_last(Probe(data), 5) == (-1, -1)
    assert first_last(Probe([]), 5) == (-1, -1)


def test_search_rotated():
    data = [15, 18, 2, 3, 6, 12]
    for i, x in enumerate(data):
        assert search_rotated(Probe(data), x) == i
    assert search_rotated(Probe(data), 4) == -1
    assert search_rotated(Probe([1]), 1) == 0
    assert search_rotated(Probe([]), 1) == -1
    base = list(range(0, 40, 2))
    for k in range(len(base)):
        rot = base[k:] + base[:k]
        for i, x in enumerate(rot):
            assert search_rotated(Probe(rot), x) == i
        assert search_rotated(Probe(rot), 7) == -1


def test_large_inputs_stay_logarithmic():
    rng = random.Random(8)
    data = sorted(rng.choices(range(10**6), k=200_000))
    for _ in range(300):
        t = rng.randrange(10**6)
        p = Probe(data)
        lo = lower_bound(p, t)
        assert all(x < t for x in data[max(lo - 1, 0):lo]) and (lo == len(data) or data[lo] >= t)
        first, last = first_last(Probe(data), t)
        if first != -1:
            assert data[first] == data[last] == t
            assert (first == 0 or data[first - 1] < t) and (last == len(data) - 1 or data[last + 1] > t)
    distinct = sorted(set(data))
    k = len(distinct) // 3
    rot = distinct[k:] + distinct[:k]
    for i in range(0, len(rot), 997):
        assert search_rotated(Probe(rot), rot[i]) == i
