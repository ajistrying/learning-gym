import random
import signal
from contextlib import contextmanager

from exercise import almost_palindrome, alphabet_order, price_spans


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
        assert almost_palindrome("racecar") is True
        assert almost_palindrome("racecars") is True
        assert almost_palindrome("abca") is True
        assert almost_palindrome("abc") is False
        assert almost_palindrome("") is True and almost_palindrome("x") is True and almost_palindrome("xy") is True

    def test_tricky_choice_of_side(self):
        assert almost_palindrome("cbbcc") is True       # delete the last c, not the first
        assert almost_palindrome("ccbbc") is True       # delete the first c
        assert almost_palindrome("abcddcbea") is True
        assert almost_palindrome("abxcdcba") is True
        assert almost_palindrome("abxcdcyba") is False  # needs two deletions

    def test_brute_force_agreement(self):
        def brute(s):
            return any((t := s[:i] + s[i + 1:]) == t[::-1] for i in range(len(s))) or s == s[::-1]
        rng = random.Random(1)
        for _ in range(500):
            s = "".join(rng.choice("ab") for _ in range(rng.randint(0, 9)))
            assert almost_palindrome(s) == brute(s), s

    def test_large(self):
        n = 100_000
        with time_limit(1, "n is up to 2*10^5: aim for O(n)"):
            assert almost_palindrome("a" * n + "bcd" + "a" * n) is False
            assert almost_palindrome("a" * n + "b" + "a" * (n + 1)) is True


class TestProblemB:
    def test_examples(self):
        assert price_spans([100, 80, 60, 70, 60, 75, 85]) == [1, 1, 1, 2, 1, 4, 6]
        assert price_spans([]) == []
        assert price_spans([5]) == [1]
        assert price_spans([3, 3, 3]) == [1, 2, 3]  # equal prices extend the span
        assert price_spans([1, 2, 3, 4]) == [1, 2, 3, 4]
        assert price_spans([4, 3, 2, 1]) == [1, 1, 1, 1]

    def test_brute_force_agreement(self):
        rng = random.Random(2)
        for _ in range(200):
            p = [rng.randint(1, 6) for _ in range(rng.randint(0, 20))]
            want = []
            for i in range(len(p)):
                j = i
                while j >= 0 and p[j] <= p[i]:
                    j -= 1
                want.append(i - j)
            assert price_spans(p) == want, p

    def test_large(self):
        n = 200_000
        rising = list(range(n))
        with time_limit(1, "n is up to 2*10^5: aim for O(n) overall"):
            out = price_spans(rising)
            saw = price_spans([n - i if i % 2 else i for i in range(n)])
        assert out[-1] == n and out[12345] == 12346
        assert len(saw) == n


def respects(words, order):
    """True if `order` lists every letter once and sorts `words` consistently."""
    letters = {c for w in words for c in w}
    if sorted(order) != sorted(letters):
        return False
    rank = {c: i for i, c in enumerate(order)}
    keyed = [[rank[c] for c in w] for w in words]
    return all(x <= y for x, y in zip(keyed, keyed[1:]))


class TestProblemC:
    def test_examples(self):
        words = ["wrt", "wrf", "er", "ett", "rftt"]
        assert alphabet_order(words) == "wertf"
        assert respects(["z", "x"], alphabet_order(["z", "x"]))
        assert alphabet_order(["z", "x", "z"]) == ""   # z < x and x < z
        assert alphabet_order(["abc", "ab"]) == ""     # a longer word can't precede its own prefix

    def test_unconstrained_letters_still_appear(self):
        out = alphabet_order(["ab", "ad", "c"])
        assert respects(["ab", "ad", "c"], out) and len(out) == 4
        assert sorted(alphabet_order(["q"])) == ["q"]
        assert alphabet_order(["same", "same"]) != ""

    def test_longer_cycle(self):
        assert alphabet_order(["ab", "bc", "ca", "cb", "ac"]) == ""

    def test_random_hidden_alphabets(self):
        rng = random.Random(88)
        for _ in range(30):
            alpha = list("abcdefghijklmnopqrstuvwxyz")
            rng.shuffle(alpha)
            rank = {c: i for i, c in enumerate(alpha)}
            words = sorted(("".join(rng.choice(alpha[:8]) for _ in range(rng.randint(1, 5))) for _ in range(40)),
                           key=lambda w: [rank[c] for c in w])
            assert respects(words, alphabet_order(words)), words

    def test_large(self):
        rng = random.Random(7)
        alpha = list("abcdefghijklmnopqrstuvwxyz")
        rng.shuffle(alpha)
        rank = {c: i for i, c in enumerate(alpha)}
        words = sorted(("".join(rng.choice(alpha) for _ in range(rng.randint(1, 30))) for _ in range(20_000)),
                       key=lambda w: [rank[c] for c in w])
        with time_limit(1, "total input is up to ~10^6 characters: one pass to build constraints, then linear work"):
            out = alphabet_order(words)
        assert respects(words, out)
