import random
import signal
from contextlib import contextmanager

import pytest

from exercise import MerkleTree, diff, range_of

N = 1024
DATA = {f"row:{i}": f"v{i}" for i in range(20_000)}


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: does set() rehash only one leaf-to-root path?")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_diff(d1, d2, n):
    def split(d):
        parts = [{} for _ in range(n)]
        for k, v in d.items():
            parts[range_of(k, n)][k] = v
        return parts
    return [r for r, (x, y) in enumerate(zip(split(d1), split(d2))) if x != y]


@pytest.fixture(scope="module")
def base():
    return MerkleTree(DATA, N)


def test_rejects_non_power_of_two():
    for n in (0, 3, 1000):
        with pytest.raises(ValueError):
            MerkleTree({}, n)


def test_root_is_order_independent_and_value_sensitive(base):
    shuffled = list(DATA.items())
    random.Random(1).shuffle(shuffled)
    assert MerkleTree(dict(shuffled), N).root == base.root
    changed = dict(DATA, **{"row:7": "different"})
    assert MerkleTree(changed, N).root != base.root
    assert MerkleTree({}, N).root != base.root
    assert isinstance(base.root, bytes) and len(base.root) == 32


def test_encoding_is_unambiguous():
    # Same concatenated text, different key/value split: must not collide.
    a = MerkleTree({"ab": "c"}, 1)
    b = MerkleTree({"a": "bc"}, 1)
    assert a.root != b.root


def test_identical_trees_cost_one_comparison(base):
    assert diff(base, MerkleTree(dict(DATA), N)) == ([], 1)


def test_single_difference_costs_one_path():
    a = MerkleTree(DATA, N)
    b = MerkleTree(dict(DATA, **{"row:123": "stale"}), N)
    ranges, comparisons = diff(a, b)
    assert ranges == [range_of("row:123", N)]
    assert comparisons == 1 + 2 * 10  # root, then both children at each of log2(1024) levels


def test_missing_key_is_a_difference(base):
    data = dict(DATA)
    del data["row:42"]
    ranges, _ = diff(base, MerkleTree(data, N))
    assert ranges == [range_of("row:42", N)]


def test_few_differences_match_brute_force_within_bound(base):
    rng = random.Random(86)
    replica = dict(DATA)
    for i in rng.sample(range(20_000), 8):
        replica[f"row:{i}"] = "stale"
    replica["row:new"] = "only on the replica"
    ranges, comparisons = diff(base, MerkleTree(replica, N))
    expected = brute_diff(DATA, replica, N)
    assert ranges == expected
    assert comparisons <= 1 + 2 * len(expected) * 10


def test_everything_different_visits_every_node():
    a = MerkleTree(DATA, N)
    b = MerkleTree({k: v + "!" for k, v in DATA.items()}, N)
    ranges, comparisons = diff(a, b)
    assert ranges == list(range(N))
    assert comparisons == 2 * N - 1


def test_single_range_tree():
    ranges, comparisons = diff(MerkleTree({"a": "1"}, 1), MerkleTree({"a": "2"}, 1))
    assert (ranges, comparisons) == ([0], 1)


def test_mismatched_layouts_raise():
    with pytest.raises(ValueError):
        diff(MerkleTree({}, 4), MerkleTree({}, 8))


def test_incremental_updates_match_a_rebuild():
    rng = random.Random(7)
    tree, data = MerkleTree(DATA, N), dict(DATA)
    for _ in range(300):
        k = f"row:{rng.randrange(25_000)}"
        if k in data and rng.random() < 0.3:
            tree.delete(k)
            del data[k]
        else:
            v = str(rng.random())
            tree.set(k, v)
            data[k] = v
    rebuilt = MerkleTree(data, N)
    assert tree.root == rebuilt.root
    assert diff(tree, rebuilt) == ([], 1)


def test_set_is_logarithmic():
    tree = MerkleTree(DATA, 4096)
    with time_limit(1.5):
        for i in range(3000):
            tree.set(f"row:{i}", "x")
    assert tree.root == MerkleTree({**DATA, **{f"row:{i}": "x" for i in range(3000)}}, 4096).root
