import random
import signal
from collections import deque
from contextlib import contextmanager

from exercise import can_jump, min_jumps


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: one greedy pass is O(n); a DP over every jump length is O(n^2)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def bfs(nums):
    """Fewest jumps by plain BFS over indices (slow but obviously right); -1 if unreachable."""
    dist = [0] + [-1] * (len(nums) - 1)
    q = deque([0])
    while q:
        i = q.popleft()
        for j in range(i + 1, min(len(nums), i + nums[i] + 1)):
            if dist[j] == -1:
                dist[j] = dist[i] + 1
                q.append(j)
    return dist[-1]


def test_can_jump_examples():
    assert can_jump([2, 3, 1, 1, 4]) is True
    assert can_jump([3, 2, 1, 0, 4]) is False  # every path lands on the 0 at index 3
    assert can_jump([0]) is True  # already at the last index
    assert can_jump([0, 1]) is False
    assert can_jump([1, 0]) is True
    assert can_jump([2, 0, 0]) is True
    assert can_jump([1, 1, 0, 1]) is False


def test_min_jumps_examples():
    assert min_jumps([2, 3, 1, 1, 4]) == 2  # 0 -> 1 -> 4, not "jump as far as possible" (0 -> 2 -> 3 -> 4)
    assert min_jumps([2, 3, 0, 1, 4]) == 2
    assert min_jumps([0]) == 0
    assert min_jumps([1]) == 0
    assert min_jumps([1, 1, 1, 1]) == 3
    assert min_jumps([5, 0, 0, 0, 0, 0]) == 1
    assert min_jumps([1, 2, 1, 1, 1]) == 3
    assert min_jumps([10, 1]) == 1


def test_min_jumps_unreachable():
    assert min_jumps([0, 1]) == -1
    assert min_jumps([3, 2, 1, 0, 4]) == -1
    assert min_jumps([1, 0, 1]) == -1


def test_random_against_bfs():
    rng = random.Random(56)
    for _ in range(500):
        nums = [rng.randint(0, 4) for _ in range(rng.randint(1, 15))]
        want = bfs(nums)
        assert can_jump(nums) is (want != -1), nums
        assert min_jumps(nums) == want, nums


def test_does_not_mutate():
    nums = [2, 3, 1, 1, 4]
    can_jump(nums)
    min_jumps(nums)
    assert nums == [2, 3, 1, 1, 4]


def test_large_inputs_are_linear():
    n = 200_000
    big = [n] * n  # a DP that tries every jump length from every index does ~n^2/2 work here
    with time_limit(1.0):
        assert can_jump(big) is True
        assert min_jumps(big) == 1
    ones = [1] * n
    with time_limit(1.0):
        assert can_jump(ones) is True
        assert min_jumps(ones) == n - 1
    blocked = [n // 2] + [1] * (n // 2 - 1) + [0] + [1] * (n // 2)  # big jump lands right on the 0
    with time_limit(1.0):
        assert can_jump(blocked) is False
        assert min_jumps(blocked) == -1
    stairs = [i % 7 + 1 for i in range(n)]
    with time_limit(1.0):
        got = min_jumps(stairs)
    assert got == bfs(stairs)
