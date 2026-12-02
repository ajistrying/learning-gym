import random

from exercise import insert_interval, merge_intervals


def brute_merge(intervals):
    points = set()
    for s, e in intervals:
        points.update(range(2 * s, 2 * e + 1))  # doubled so touching integers stay connected
    out = []
    for p in sorted(points):
        if out and p == out[-1][1] + 1:
            out[-1][1] = p
        else:
            out.append([p, p])
    return [(s // 2, e // 2) for s, e in out]


def test_examples():
    assert merge_intervals([(1, 3), (8, 10), (2, 6), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]
    assert merge_intervals([(1, 4), (4, 5)]) == [(1, 5)]
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]
    assert merge_intervals([]) == []
    assert merge_intervals([(5, 5)]) == [(5, 5)]


def test_does_not_mutate():
    data = [(3, 4), (1, 2)]
    merge_intervals(data)
    assert data == [(3, 4), (1, 2)]


def test_merge_random():
    rng = random.Random(24)
    for _ in range(300):
        iv = []
        for _ in range(rng.randint(0, 8)):
            s = rng.randint(0, 30)
            iv.append((s, s + rng.randint(0, 6)))
        assert merge_intervals(iv) == brute_merge(iv), iv


def test_insert_examples():
    base = [(1, 2), (3, 5), (6, 7), (8, 10), (12, 16)]
    assert insert_interval(base, (4, 8)) == [(1, 2), (3, 10), (12, 16)]
    assert insert_interval([(1, 3), (6, 9)], (2, 5)) == [(1, 5), (6, 9)]
    assert insert_interval([], (4, 6)) == [(4, 6)]
    assert insert_interval([(5, 7)], (1, 2)) == [(1, 2), (5, 7)]
    assert insert_interval([(1, 2)], (5, 7)) == [(1, 2), (5, 7)]
    assert insert_interval([(1, 2), (5, 6)], (0, 9)) == [(0, 9)]
    assert insert_interval([(1, 2), (5, 6)], (2, 5)) == [(1, 6)]


def test_insert_random_matches_merge():
    rng = random.Random(25)
    for _ in range(300):
        iv = merge_intervals([(s, s + rng.randint(0, 4)) for s in rng.sample(range(40), rng.randint(0, 8))])
        s = rng.randint(0, 45)
        new = (s, s + rng.randint(0, 8))
        assert insert_interval(iv, new) == merge_intervals(iv + [new]), (iv, new)
