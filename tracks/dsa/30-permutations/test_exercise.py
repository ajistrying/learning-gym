import inspect
import itertools as it  # the TESTS may use it; your exercise may not
import time

import exercise
from exercise import permutations, unique_permutations


def test_no_itertools():
    assert "itertools" not in inspect.getsource(exercise)


def test_small():
    assert permutations([]) == [[]]
    assert permutations([7]) == [[7]]
    assert permutations([1, 2, 3]) == [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]


def test_order_follows_positions_not_values():
    assert permutations(["b", "a"]) == [["b", "a"], ["a", "b"]]


def test_bigger_matches_reference():
    items = list("wxyzuv")
    assert permutations(items) == [list(p) for p in it.permutations(items)]


def test_unique():
    assert unique_permutations(["a", "a", "b"]) == [["a", "a", "b"], ["a", "b", "a"], ["b", "a", "a"]]
    assert unique_permutations([]) == [[]]
    assert unique_permutations([2, 2, 2]) == [[2, 2, 2]]
    items = [3, 1, 3, 2, 1]
    assert unique_permutations(items) == sorted(map(list, set(it.permutations(items))))


def test_unique_does_not_generate_duplicates():
    start = time.perf_counter()
    assert unique_permutations([0] * 10) == [[0] * 10]
    assert len(unique_permutations([1] * 5 + [2] * 5)) == 252
    assert time.perf_counter() - start < 0.5, "prune duplicates while building, don't dedupe afterwards"
