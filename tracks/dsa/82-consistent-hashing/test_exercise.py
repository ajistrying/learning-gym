import bisect
import signal
from collections import Counter
from contextlib import contextmanager

import pytest

from exercise import HashRing, stable_hash

KEYS = [f"user:{i}" for i in range(20_000)]


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: is get_node a binary search over sorted positions?")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_owner(key, points):
    """First vnode clockwise from the key's position (>=), wrapping to the smallest."""
    h = stable_hash(key)
    for p, n in points:
        if p >= h:
            return n
    return points[0][1]


def test_empty_ring_raises():
    with pytest.raises(LookupError):
        HashRing().get_node("k")


def test_single_node_owns_everything():
    r = HashRing(["a"])
    assert {r.get_node(k) for k in KEYS[:500]} == {"a"}
    assert r.nodes() == ["a"]


def test_placement_matches_the_ring_definition():
    nodes = ["n1", "n2", "n3", "n4"]
    for vnodes in (1, 3):
        r = HashRing(nodes, vnodes=vnodes)
        points = sorted((stable_hash(f"{n}#{i}"), n) for n in nodes for i in range(vnodes))
        for k in KEYS[:400]:
            assert r.get_node(k) == brute_owner(k, points), (k, vnodes)


def test_duplicate_and_missing_nodes():
    r = HashRing(["a", "b"])
    with pytest.raises(ValueError):
        r.add_node("a")
    with pytest.raises(KeyError):
        r.remove_node("zzz")
    r.remove_node("a")
    assert r.nodes() == ["b"]
    assert r.get_node("anything") == "b"


def test_adding_a_node_moves_about_one_over_n_keys_and_only_to_it():
    nodes = [f"node{i}" for i in range(9)]
    r = HashRing(nodes, vnodes=150)
    before = {k: r.get_node(k) for k in KEYS}
    r.add_node("node9")
    moved = [k for k in KEYS if r.get_node(k) != before[k]]
    assert all(r.get_node(k) == "node9" for k in moved), "keys may only move to the new node"
    frac = len(moved) / len(KEYS)
    assert 0.07 < frac < 0.13, f"expected ~1/10 of keys to move, got {frac:.3f}"


def test_removing_a_node_only_moves_its_keys():
    nodes = [f"node{i}" for i in range(10)]
    r = HashRing(nodes, vnodes=150)
    before = {k: r.get_node(k) for k in KEYS}
    r.remove_node("node3")
    for k in KEYS:
        if before[k] != "node3":
            assert r.get_node(k) == before[k]
        else:
            assert r.get_node(k) != "node3"


def test_remove_then_add_restores_placement():
    r = HashRing([f"n{i}" for i in range(5)], vnodes=50)
    before = [r.get_node(k) for k in KEYS[:2000]]
    r.remove_node("n2")
    r.add_node("n2")
    assert [r.get_node(k) for k in KEYS[:2000]] == before


def test_virtual_nodes_balance_the_load():
    nodes = [f"node{i}" for i in range(10)]
    ring = HashRing(nodes, vnodes=200)
    load = Counter(ring.get_node(k) for k in KEYS)
    assert set(load) == set(nodes)
    mean = len(KEYS) / len(nodes)
    assert max(load.values()) / mean < 1.25, load


def test_get_nodes_preference_list():
    nodes = [f"n{i}" for i in range(6)]
    r = HashRing(nodes, vnodes=20)
    for k in KEYS[:300]:
        pref = r.get_nodes(k, 3)
        assert len(pref) == 3 and len(set(pref)) == 3
        assert pref[0] == r.get_node(k)
    assert sorted(r.get_nodes("x", 99)) == nodes  # asking for more than exist returns all, distinct


def test_get_nodes_walks_clockwise():
    nodes = ["a", "b", "c", "d"]
    r = HashRing(nodes, vnodes=2)
    points = sorted((stable_hash(f"{n}#{i}"), n) for n in nodes for i in range(2))
    positions = [p for p, _ in points]
    for k in KEYS[:200]:
        start = bisect.bisect_left(positions, stable_hash(k))
        expected = []
        for j in range(len(points)):
            n = points[(start + j) % len(points)][1]
            if n not in expected:
                expected.append(n)
        assert r.get_nodes(k, 4) == expected


def test_lookups_are_logarithmic():
    r = HashRing([f"node{i}" for i in range(60)], vnodes=100)
    with time_limit(1.5):
        for k in KEYS * 2:
            r.get_node(k)
