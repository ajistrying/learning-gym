import random
import time

from exercise import can_attend_all, min_rooms


def brute_rooms(meetings):
    if not meetings:
        return 0
    return max(sum(1 for s, e in meetings if s <= t < e) for t in range(0, 101))


def test_examples():
    assert min_rooms([(0, 30), (5, 10), (15, 20)]) == 2
    assert min_rooms([(1, 5), (5, 10)]) == 1
    assert min_rooms([]) == 0
    assert min_rooms([(1, 2), (1, 2), (1, 2)]) == 3
    assert can_attend_all([(7, 10), (2, 4)])
    assert not can_attend_all([(0, 30), (5, 10)])
    assert can_attend_all([(1, 5), (5, 10)])
    assert can_attend_all([])


def test_random_against_brute_force():
    rng = random.Random(26)
    for _ in range(300):
        meetings = []
        for _ in range(rng.randint(0, 10)):
            s = rng.randint(0, 90)
            meetings.append((s, s + rng.randint(1, 10)))
        assert min_rooms(meetings) == brute_rooms(meetings), meetings
        assert can_attend_all(meetings) == (brute_rooms(meetings) <= 1)


def test_large_input():
    rng = random.Random(27)
    meetings = [(s, s + rng.randint(1, 50)) for s in (rng.randint(0, 10**6) for _ in range(100_000))]
    start = time.perf_counter()
    rooms = min_rooms(meetings)
    assert time.perf_counter() - start < 1.5
    assert 1 <= rooms <= 50
