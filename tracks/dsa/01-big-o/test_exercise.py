import math

from exercise import classify, count_halving, count_square, count_triangle


def run_loops(n):
    a = sum(1 for i in range(n) for j in range(n))
    b = sum(1 for i in range(n) for j in range(i + 1, n))
    c, m = 0, n
    while m > 1:
        m //= 2
        c += 1
    return a, b, c


def test_matches_the_real_loops():
    for n in [0, 1, 2, 3, 4, 7, 8, 9, 31, 32, 33, 100]:
        assert (count_square(n), count_triangle(n), count_halving(n)) == run_loops(n), n


def test_examples():
    assert count_square(3) == 9
    assert count_triangle(4) == 6
    assert count_halving(8) == 3
    assert count_halving(1) == 0


def test_huge_inputs_are_instant():
    n = 10**12
    assert count_square(n) == 10**24
    assert count_triangle(n) == n * (n - 1) // 2
    assert count_halving(n) == 39


def test_classify():
    assert classify(lambda n: 7) == "O(1)"
    assert classify(lambda n: math.log2(n)) == "O(log n)"
    assert classify(lambda n: 3 * n + 10) == "O(n)"
    assert classify(lambda n: n * (n - 1) // 2) == "O(n^2)"
    assert classify(count_triangle) == "O(n^2)"
    assert classify(lambda n: max(count_halving(n), 1)) == "O(log n)"
