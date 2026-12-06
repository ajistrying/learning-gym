"""Write tests for impl.LRUCache (read impl.py; the class docstring is the spec).

Its bugs hide in SEQUENCES of operations: the result of one call depends on every call before it.
A few hand-written stories are a good start, but the strong move is model-based testing:
1. write a tiny Model of the cache that is obviously correct (slow is fine);
2. run long sequences of random operations on both, and compare after every step;
3. optionally let Hypothesis drive it: hypothesis.stateful.RuleBasedStateMachine with @rule and
   @invariant, then `TestSomething = YourMachine.TestCase` so pytest collects it.

Run `gym check`: your tests must pass on impl.py AND fail on each planted buggy variant.
"""
import random

import pytest
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule

from impl import LRUCache


def test_least_recently_used_key_is_evicted():
    c = LRUCache(2)
    c.put("a", 1)
    c.put("b", 2)
    c.put("c", 3)
    assert c.keys() == ["b", "c"]
    assert c.get("a") is None


# TODO: more tests, then a model to compare against.
