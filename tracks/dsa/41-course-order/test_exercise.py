import random
import time

from exercise import course_order


def assert_valid(n, prereqs, order):
    assert order is not None, "a valid order exists"
    assert sorted(order) == list(range(n)), "every course exactly once"
    pos = {c: i for i, c in enumerate(order)}
    for course, needs in prereqs:
        assert pos[needs] < pos[course], f"{needs} must come before {course}"


def test_examples():
    assert course_order(2, [(1, 0)]) == [0, 1]
    assert course_order(2, [(1, 0), (0, 1)]) is None
    assert sorted(course_order(3, [])) == [0, 1, 2]
    assert course_order(0, []) == []


def test_diamond_and_duplicates():
    prereqs = [(1, 0), (2, 0), (3, 1), (3, 2), (3, 1)]
    assert_valid(4, prereqs, course_order(4, prereqs))


def test_self_loop_and_hidden_cycle():
    assert course_order(1, [(0, 0)]) is None
    assert course_order(5, [(1, 0), (2, 1), (3, 2), (1, 3), (4, 0)]) is None


def test_random_dags():
    rng = random.Random(33)
    for _ in range(100):
        n = rng.randint(1, 12)
        rank = list(range(n))
        rng.shuffle(rank)
        prereqs = []
        for _ in range(rng.randint(0, 25)):
            a, b = rng.randrange(n), rng.randrange(n)
            if rank[a] < rank[b]:
                prereqs.append((b, a))
        assert_valid(n, prereqs, course_order(n, prereqs))


def test_large_chain():
    n = 100_000
    prereqs = [(i + 1, i) for i in range(n - 1)]
    random.Random(34).shuffle(prereqs)
    start = time.perf_counter()
    assert course_order(n, prereqs) == list(range(n))
    assert course_order(n, prereqs + [(0, n - 1)]) is None
    assert time.perf_counter() - start < 1.5
