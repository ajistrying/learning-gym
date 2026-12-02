import itertools
import time

from exercise import combination_sum, combination_sum_once


def test_examples():
    assert combination_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]
    assert combination_sum([2, 3, 5], 8) == [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
    assert combination_sum([2], 1) == []
    assert combination_sum([4, 2], 0) == [[]]


def test_unsorted_input():
    assert combination_sum([7, 3, 2, 6], 7) == [[2, 2, 3], [7]]


def test_once_examples():
    assert combination_sum_once([10, 1, 2, 7, 6, 1, 5], 8) == [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]
    assert combination_sum_once([2, 5, 2, 1, 2], 5) == [[1, 2, 2], [5]]
    assert combination_sum_once([3], 2) == []
    assert combination_sum_once([1, 1], 0) == [[]]


def test_once_matches_brute_force():
    cands = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    for target in range(0, 20):
        expected = sorted({tuple(sorted(c)) for r in range(len(cands) + 1)
                           for c in itertools.combinations(cands, r) if sum(c) == target})
        assert combination_sum_once(cands, target) == [list(c) for c in expected], target


def test_pruning_keeps_it_fast():
    start = time.perf_counter()
    out = combination_sum([7, 11, 13, 17, 19, 23], 120)
    assert all(sum(c) == 120 for c in out) and len(out) == len(set(map(tuple, out)))
    assert combination_sum_once([1] * 20 + [50], 70) == [[1] * 20 + [50]]
    assert time.perf_counter() - start < 1.5
