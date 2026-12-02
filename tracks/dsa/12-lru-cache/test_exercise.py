import inspect
import random
import signal
from contextlib import contextmanager

import exercise
from exercise import LRUCache


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: are get/put really O(1)?")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def test_no_library_shortcuts():
    src = inspect.getsource(exercise)
    assert "OrderedDict" not in src and "lru_cache" not in src


def test_example_eviction():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    assert c.get("a") == 1
    c.put("c", 3)
    assert c.get("b") is None and c.get("b", -1) == -1
    assert c.keys() == ["a", "c"] and len(c) == 2


def test_update_refreshes_recency():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 10)
    c.put("c", 3)
    assert c.keys() == ["a", "c"] and c.get("a") == 10


def test_miss_changes_nothing():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(3) is None
    assert c.keys() == [1, 2]


def test_capacity_one():
    c = LRUCache(1)
    c.put("x", 1)
    c.put("y", 2)
    assert c.keys() == ["y"] and c.get("x") is None and c.get("y") == 2


def test_against_reference_model():
    rng = random.Random(4)
    cap = 5
    c, ref = LRUCache(cap), []  # ref: list of (key, value), LRU first
    for _ in range(3000):
        k = rng.randrange(10)
        if rng.random() < 0.5:
            hit = [kv for kv in ref if kv[0] == k]
            assert c.get(k) == (hit[0][1] if hit else None)
            if hit:
                ref.remove(hit[0])
                ref.append(hit[0])
        else:
            v = rng.randrange(1000)
            ref = [kv for kv in ref if kv[0] != k] + [(k, v)]
            ref = ref[-cap:]
            c.put(k, v)
        assert c.keys() == [kv[0] for kv in ref]


def test_performance_with_large_capacity():
    c = LRUCache(20_000)
    rng = random.Random(9)
    with time_limit(2):
        for i in range(150_000):
            if i % 2:
                c.get(rng.randrange(40_000))
            else:
                c.put(rng.randrange(40_000), i)
    assert len(c) <= 20_000
