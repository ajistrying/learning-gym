import signal
from contextlib import contextmanager

import pytest

from exercise import HashMap


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: are lookups really O(1)?")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


class Clash:
    """Different keys that all share one hash value."""
    def __init__(self, name):
        self.name = name

    def __hash__(self):
        return 42

    def __eq__(self, other):
        return isinstance(other, Clash) and other.name == self.name


def test_put_get_overwrite():
    m = HashMap()
    m.put("a", 1)
    m.put("b", 2)
    m.put("a", 3)
    assert m.get("a") == 3 and m.get("b") == 2 and len(m) == 2
    assert m.get("zzz") is None and m.get("zzz", 0) == 0
    assert "a" in m and "c" not in m


def test_remove():
    m = HashMap()
    m.put(("x", 1), "tuple key")
    assert m.remove(("x", 1)) == "tuple key"
    assert len(m) == 0 and ("x", 1) not in m
    with pytest.raises(KeyError):
        m.remove(("x", 1))


def test_collisions_are_kept_apart():
    m = HashMap()
    a, b, c = Clash("a"), Clash("b"), Clash("c")
    m.put(a, 1)
    m.put(b, 2)
    m.put(c, 3)
    assert (m.get(a), m.get(b), m.get(c)) == (1, 2, 3)
    m.remove(b)
    assert m.get(b) is None and m.get(c) == 3 and len(m) == 2


def test_structure_is_list_of_lists():
    m = HashMap(4)
    assert type(m._buckets) is list and len(m._buckets) == 4
    assert all(type(b) is list for b in m._buckets)


def test_resizes_on_load_factor():
    m = HashMap(4)
    for i in range(3):
        m.put(i, i)
    assert len(m._buckets) == 4  # 3/4 = 0.75 is not above the limit
    m.put(3, 3)
    assert len(m._buckets) == 8
    assert sorted(m.keys()) == [0, 1, 2, 3]
    assert all(m.get(i) == i for i in range(4))


def test_chains_stay_short():
    m = HashMap()
    for i in range(10_000):
        m.put(i * 7919, i)
    assert len(m._buckets) >= 10_000 / 0.75
    assert max(len(b) for b in m._buckets) <= 10


def test_performance():
    m = HashMap()
    n = 60_000
    with time_limit(2):
        for i in range(n):
            m.put(f"k{i}", i)
        assert all(m.get(f"k{i}") == i for i in range(n))
    assert len(m) == n
