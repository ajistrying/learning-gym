import random

import pytest
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule

from impl import LRUCache

_MISSING = object()


class Model:
    """The oracle: obviously correct, too slow to ship. A dict keeps insertion order, so
    'move to most recent' is pop + re-insert, and the least recent key is the first one."""

    def __init__(self, capacity):
        self.capacity, self.d = capacity, {}

    def get(self, key, default=None):
        if key not in self.d:
            return default
        self.d[key] = self.d.pop(key)
        return self.d[key]

    def put(self, key, value):
        self.d.pop(key, None)
        if len(self.d) == self.capacity:
            del self.d[next(iter(self.d))]
        self.d[key] = value

    def delete(self, key):
        return self.d.pop(key, _MISSING) is not _MISSING


# --- 1. Example sequences: each one tells a story about recency. ---------------------------------

def test_get_protects_a_key_from_eviction():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    assert c.get("a") == 1      # a is now most recent
    c.put("c", 3)               # so b is evicted, not a
    assert c.keys() == ["a", "c"]
    assert c.get("b") is None and c.get("b", "dflt") == "dflt"


def test_overwrite_refreshes_and_never_evicts():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    c.put("a", 10)              # full, but overwriting: nothing evicted
    assert c.keys() == ["b", "a"] and len(c) == 2
    c.put("c", 3)
    assert c.keys() == ["a", "c"]
    assert c.get("a") == 10


def test_capacity_must_be_positive():
    with pytest.raises(ValueError, match="capacity"):
        LRUCache(0)


# --- 2. Model-based: long random sequences, compared to the model after every step. -------------

@pytest.mark.parametrize("seed", range(20))
def test_random_operation_sequences_match_the_model(seed):
    rng = random.Random(seed)            # fixed seed: a failure reproduces on the next run
    capacity = rng.randint(1, 4)
    cache, model, log = LRUCache(capacity), Model(capacity), [f"LRUCache({capacity})"]
    for _ in range(200):
        op, key = rng.choice(["get", "put", "delete"]), rng.randint(0, 5)
        if op == "put":
            value = rng.randint(0, 99)
            log.append(f"put({key}, {value})")
            cache.put(key, value), model.put(key, value)
        else:
            log.append(f"{op}({key})")
            assert getattr(cache, op)(key) == getattr(model, op)(key), log
        assert cache.keys() == list(model.d), log
        assert len(cache) == len(model.d), log


# --- 3. Hypothesis does the same, and shrinks a failure to the shortest sequence. ---------------

class LRUMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.cache, self.model = LRUCache(3), Model(3)

    @rule(key=st.integers(0, 5), value=st.integers())
    def put(self, key, value):
        self.cache.put(key, value)
        self.model.put(key, value)

    @rule(key=st.integers(0, 5))
    def get(self, key):
        assert self.cache.get(key) == self.model.get(key)

    @rule(key=st.integers(0, 5))
    def delete(self, key):
        assert self.cache.delete(key) == self.model.delete(key)

    @invariant()
    def same_keys_in_same_order(self):
        assert self.cache.keys() == list(self.model.d)
        assert len(self.cache) == len(self.model.d)
        assert all(k in self.cache for k in self.model.d)


TestLRUMachine = LRUMachine.TestCase
