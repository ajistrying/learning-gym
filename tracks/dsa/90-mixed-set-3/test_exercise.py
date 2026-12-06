import random
import signal
from contextlib import contextmanager

from exercise import MOD, decode_count, least_effort, longest_stretch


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
        log = ["ana", "bo", "ana", "cy", "cy", "bo", "cy"]
        assert longest_stretch(log, 2) == 4  # cy cy bo cy
        assert longest_stretch(log, 1) == 2
        assert longest_stretch(log, 3) == 7
        assert longest_stretch([], 2) == 0
        assert longest_stretch(["x", "y"], 0) == 0
        assert longest_stretch([1, 2, 1, 2, 3], 2) == 4  # ids can be any hashable

    def test_brute_force_agreement(self):
        rng = random.Random(7)
        for _ in range(300):
            log = [rng.choice("abcd") for _ in range(rng.randint(0, 15))]
            k = rng.randint(0, 4)
            want = max((j - i for i in range(len(log)) for j in range(i, len(log) + 1)
                        if len(set(log[i:j])) <= k), default=0)
            assert longest_stretch(log, k) == want, (log, k)

    def test_large(self):
        rng = random.Random(8)
        log = [rng.randrange(50) for _ in range(200_000)]
        with time_limit(1.5, "the log has up to 2*10^5 entries: aim for O(n)"):
            got = longest_stretch(log, 40)
            assert longest_stretch(log, 50) == 200_000
        assert 40 <= got < 200_000


class TestProblemB:
    def test_examples(self):
        assert decode_count("12") == 2        # AB, L
        assert decode_count("226") == 3       # BBF, BZ, VF
        assert decode_count("06") == 0        # no code starts with 0
        assert decode_count("10") == 1        # J only
        assert decode_count("100") == 0       # "00" can't be split
        assert decode_count("27") == 1        # 27 is not a letter
        assert decode_count("1") == 1

    def test_brute_force_agreement(self):
        def brute(s):
            if not s:
                return 1
            total = 0
            if s[0] != "0":
                total += brute(s[1:])
                if len(s) >= 2 and int(s[:2]) <= 26:
                    total += brute(s[2:])
            return total
        rng = random.Random(9)
        for _ in range(300):
            s = "".join(rng.choice("0122367") for _ in range(rng.randint(1, 14)))
            assert decode_count(s) == brute(s), s

    def test_large_is_reduced_mod(self):
        with time_limit(1, "up to 10^5 digits: aim for O(n), and report the count mod 1_000_000_007"):
            got = decode_count("1" * 100_000)
            assert decode_count("10" * 50_000) == 1
        a, b = 1, 1
        for _ in range(100_000 - 1):
            a, b = b, (a + b) % MOD
        assert got == b


class TestProblemC:
    def test_examples(self):
        assert least_effort([[1, 2, 2], [3, 8, 2], [5, 3, 5]]) == 2
        assert least_effort([[1, 2, 3], [3, 8, 4], [5, 3, 5]]) == 1
        assert least_effort([[4]]) == 0
        assert least_effort([[1, 10, 6, 7, 9, 10, 4, 9]]) == 9

    def test_detour_beats_direct(self):
        heights = [
            [1, 100, 1, 1, 1],
            [1, 100, 1, 100, 1],
            [1, 1, 1, 100, 1],
        ]
        assert least_effort(heights) == 0

    def test_brute_force_agreement(self):
        def brute(h):
            rows, cols = len(h), len(h[0])
            for limit in sorted({0} | {abs(h[r][c] - h[r + dr][c + dc]) for r in range(rows) for c in range(cols)
                                       for dr, dc in ((0, 1), (1, 0)) if r + dr < rows and c + dc < cols}):
                seen, stack = {(0, 0)}, [(0, 0)]
                while stack:
                    r, c = stack.pop()
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen \
                                and abs(h[nr][nc] - h[r][c]) <= limit:
                            seen.add((nr, nc))
                            stack.append((nr, nc))
                if (rows - 1, cols - 1) in seen:
                    return limit
        rng = random.Random(10)
        for _ in range(100):
            cols = rng.randint(1, 5)
            h = [[rng.randint(0, 9) for _ in range(cols)] for _ in range(rng.randint(1, 5))]
            assert least_effort(h) == brute(h), h

    def test_large(self):
        rng = random.Random(11)
        n = 100
        h = [[rng.randint(0, 10**6) for _ in range(n)] for _ in range(n)]
        for c in range(n):           # a cheap corridor along the top row and right column
            h[0][c] = 5 + c % 3
        for r in range(n):
            h[r][n - 1] = 5 + r % 3
        with time_limit(1.5, "the grid is up to 100x100: trying every path is exponential"):
            assert least_effort(h) == 2
            flat = [[(r * 7 + c * 13) % 1000 for c in range(n)] for r in range(n)]
            assert least_effort(flat) <= 1000
