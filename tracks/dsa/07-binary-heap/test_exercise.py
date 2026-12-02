import inspect
import io
import math
import random
import tokenize

import pytest

import exercise
from exercise import MinHeap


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
    """Wraps a value and counts every comparison; fails fast if over budget."""
    count = 0
    budget = None

    def __init__(self, v):
        self.v = v

    def _tick(self):
        Key.count += 1
        if Key.budget is not None and Key.count > Key.budget:
            raise AssertionError(f"more than {Key.budget} comparisons: wrong complexity")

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


def budget(n):
    Key.count, Key.budget = 0, n


def test_no_heapq():
    assert "heapq" not in code_only(inspect.getsource(exercise)), "build the heap yourself: no heapq"


def test_push_pop_order():
    h = MinHeap()
    for x in [5, 3, 8, 1, 9, 1, 2]:
        h.push(x)
    assert h.peek() == 1 and len(h) == 7
    assert [h.pop() for _ in range(7)] == [1, 1, 2, 3, 5, 8, 9]
    with pytest.raises(IndexError):
        h.pop()
    with pytest.raises(IndexError):
        h.peek()


def test_heap_property_in_array():
    rng = random.Random(3)
    h = MinHeap()
    for _ in range(200):
        h.push(rng.randint(0, 50))
        a = h._items
        assert all(a[(i - 1) // 2] <= a[i] for i in range(1, len(a)))


def test_from_list_does_not_mutate_and_sorts():
    data = [9, 4, 7, 1, 8, 2]
    h = MinHeap.from_list(data)
    assert data == [9, 4, 7, 1, 8, 2]
    assert [h.pop() for _ in range(6)] == [1, 2, 4, 7, 8, 9]
    assert len(MinHeap.from_list([])) == 0


def test_from_list_is_linear():
    n = 4096
    items = [Key(v) for v in range(n, 0, -1)]  # descending: worst case for pushing one by one
    budget(3 * n)
    h = MinHeap.from_list(items)
    Key.budget = None
    assert h.peek().v == 1


def test_heap_sort_comparisons():
    rng = random.Random(11)
    n = 5000
    values = [rng.randint(0, 10**6) for _ in range(n)]
    h = MinHeap()
    budget(int(3 * n * math.log2(n)))
    for v in values:
        h.push(Key(v))
    out = [h.pop().v for _ in range(n)]
    Key.budget = None
    assert out == sorted(values)
