import random
import signal
from collections import Counter
from contextlib import contextmanager

from exercise import can_complete_circuit, least_interval


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: one pass for gas, a counting formula for tasks")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def completes(gas, cost, start):
    tank, n = 0, len(gas)
    for k in range(n):
        i = (start + k) % n
        tank += gas[i] - cost[i]
        if tank < 0:
            return False
    return True


def check_gas(gas, cost):
    got = can_complete_circuit(gas, cost)
    if any(completes(gas, cost, s) for s in range(len(gas))):
        assert got != -1 and 0 <= got < len(gas) and completes(gas, cost, got), (gas, cost, got)
    else:
        assert got == -1, (gas, cost, got)


def simulate(tasks, n):
    """Slot by slot: run the available task with the most copies left, else idle (known optimal)."""
    left, ready, t = Counter(tasks), {}, 0
    while +left:
        free = [x for x in left if left[x] and ready.get(x, 0) <= t]
        if free:
            x = max(free, key=lambda x: left[x])
            left[x] -= 1
            ready[x] = t + n + 1
        t += 1
    return t


def test_gas_examples():
    assert can_complete_circuit([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
    assert can_complete_circuit([2, 3, 4], [3, 4, 3]) == -1
    assert can_complete_circuit([5], [4]) == 0
    assert can_complete_circuit([4], [5]) == -1
    assert can_complete_circuit([3, 3], [3, 3]) in (0, 1)
    assert can_complete_circuit([0, 5, 2], [1, 6, 0]) == 2  # the station with the most gas (1) fails


def test_gas_random():
    rng = random.Random(58)
    for _ in range(500):
        n = rng.randint(1, 9)
        check_gas([rng.randint(0, 6) for _ in range(n)], [rng.randint(0, 6) for _ in range(n)])


def test_scheduler_examples():
    assert least_interval(list("AAABBB"), 2) == 8  # A B _ A B _ A B
    assert least_interval(list("AAABBB"), 0) == 6
    assert least_interval(list("AAAAAABCDEFG"), 2) == 16
    assert least_interval(list("ABBB"), 1) == 5  # B A B _ B (alphabetical order would take 6)
    assert least_interval(list("ABCDEF"), 3) == 6  # enough variety: no idles
    assert least_interval(list("A"), 5) == 1
    assert least_interval([], 3) == 0
    assert least_interval(list("AAABBBCCDDE"), 2) == 11  # the frames fill up: answer is len(tasks)


def test_scheduler_random_against_simulation():
    rng = random.Random(59)
    for _ in range(400):
        tasks = [rng.choice("ABCDE"[: rng.randint(1, 5)]) for _ in range(rng.randint(1, 14))]
        n = rng.randint(0, 4)
        assert least_interval(tasks, n) == simulate(tasks, n), (tasks, n)


def test_large_inputs():
    rng = random.Random(60)
    n = 200_000
    gas = [rng.randint(0, 100) for _ in range(n)]
    cost = gas[:]
    cost[-1] += 1  # total gas falls short by one: worst case for "try every start"
    with time_limit(1.0):
        assert can_complete_circuit(gas, cost) == -1
    gas = [0] * (n - 1) + [n]  # only the last station works
    cost = [1] * n
    with time_limit(1.0):
        assert can_complete_circuit(gas, cost) == n - 1
    tasks = ["A"] * 100_000 + ["B"] * 99_999
    with time_limit(1.0):  # the answer is ~10^7 slots: simulating them one by one is too slow
        assert least_interval(tasks, 100) == 99_999 * 101 + 1
