import random
import signal
from contextlib import contextmanager

from exercise import longest_consecutive_run, min_disc_length, minutes_to_infect


@contextmanager
def time_limit(seconds, why):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: {why}")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


class TestProblemA:
    def test_examples(self):
        assert longest_consecutive_run([100, 4, 200, 1, 3, 2]) == 4
        assert longest_consecutive_run([]) == 0
        assert longest_consecutive_run([7]) == 1
        assert longest_consecutive_run([1, 2, 2, 3]) == 3  # duplicates don't break or extend a run
        assert longest_consecutive_run([-2, -1, 0, 5, 6]) == 3
        assert longest_consecutive_run([10, 30, 20]) == 1

    def test_brute_force_agreement(self):
        rng = random.Random(3)
        for _ in range(200):
            a = [rng.randint(-15, 15) for _ in range(rng.randint(0, 20))]
            s, best = set(a), 0
            for v in s:
                k = 0
                while v + k in s:
                    k += 1
                best = max(best, k)
            assert longest_consecutive_run(a) == best, a

    def test_large(self):
        rng = random.Random(4)
        n = 200_000
        run = list(range(5 * 10**8, 5 * 10**8 + n // 2))
        nums = run + [rng.randrange(10**9) * 2 + 10**9 for _ in range(n // 2)]  # far-away even values
        rng.shuffle(nums)
        with time_limit(1, "n is up to 2*10^5 and values up to 10^9: aim for O(n)"):
            assert longest_consecutive_run(nums) == n // 2


class TestProblemB:
    def test_examples(self):
        assert minutes_to_infect(["#oo", "oo.", ".oo"]) == 4
        assert minutes_to_infect(["#oo", ".oo", "o.o"]) == -1  # bottom-left server is walled off
        assert minutes_to_infect(["#.#", "..."]) == 0          # nothing to infect
        assert minutes_to_infect(["ooo"]) == -1                # no infected server to start from
        assert minutes_to_infect(["..."]) == 0

    def test_several_sources_spread_together(self):
        assert minutes_to_infect(["#ooooo#"]) == 3
        assert minutes_to_infect(["#oooo", "ooooo", "oooo#"]) == 3

    def test_large(self):
        n = 300
        grid = ["o" * n for _ in range(n)]
        grid[0] = "#" + "o" * (n - 1)
        with time_limit(1, "grid is up to 300x300: visit each cell O(1) times"):
            assert minutes_to_infect(grid) == 2 * (n - 1)
        # odd rows are walls with one gap, alternating sides, so the only route snakes through every row
        walls = [("." * (n - 1) + "o") if r % 4 == 1 else ("o" + "." * (n - 1)) if r % 4 == 3 else "o" * n
                 for r in range(n)]
        walls[0] = "#" + walls[0][1:]
        with time_limit(1, "grid is up to 300x300: visit each cell O(1) times"):
            got = minutes_to_infect(walls)
        assert got > 20_000  # the infection snakes back and forth through the whole grid


class TestProblemC:
    def test_examples(self):
        assert min_disc_length([7, 2, 5, 10, 8], 2) == 18
        assert min_disc_length([1, 2, 3, 4, 5], 2) == 9
        assert min_disc_length([1, 4, 4], 3) == 4
        assert min_disc_length([5, 5, 5], 1) == 15
        assert min_disc_length([3, 1], 10) == 3  # more discs than tracks

    def test_brute_force_agreement(self):
        def brute(tracks, k):
            if k == 1 or len(tracks) == 1:
                return sum(tracks)
            return min(max(sum(tracks[:i]), brute(tracks[i:], k - 1)) for i in range(1, len(tracks)))
        rng = random.Random(5)
        for _ in range(150):
            t = [rng.randint(1, 20) for _ in range(rng.randint(1, 8))]
            k = rng.randint(1, 5)
            assert min_disc_length(t, k) == brute(t, k), (t, k)

    def test_large(self):
        rng = random.Random(6)
        tracks = [rng.randint(1, 10_000) for _ in range(100_000)]
        with time_limit(1.5, "n is up to 10^5 and discs up to n: O(n * discs) or worse is too slow"):
            best = min_disc_length(tracks, 50)
            assert min_disc_length(tracks, 100_000) == max(tracks)
        used, load = 1, 0
        for t in tracks:
            if load + t > best - 1:
                used, load = used + 1, 0
            load += t
        assert used > 50, "a smaller maximum would also fit, so this one is not minimal"
        used, load = 1, 0
        for t in tracks:
            if load + t > best:
                used, load = used + 1, 0
            load += t
        assert used <= 50
