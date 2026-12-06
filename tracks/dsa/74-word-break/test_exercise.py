import random
import signal
from contextlib import contextmanager

from exercise import all_breaks, can_break


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: the same suffix is retried exponentially often, store per-prefix answers")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def brute_all(s, words):
    if not s:
        return [""]
    out = []
    for w in set(words):
        if w and s.startswith(w):
            out += [w + (" " + rest if rest else "") for rest in brute_all(s[len(w):], words)]
    return out


def test_can_break_examples():
    assert can_break("leetcode", ["leet", "code"]) is True
    assert can_break("applepenapple", ["apple", "pen"]) is True  # words may repeat
    assert can_break("catsandog", ["cats", "dog", "sand", "and", "cat"]) is False
    assert can_break("", ["a"]) is True
    assert can_break("a", []) is False
    assert can_break("aaaaaaa", ["aaaa", "aaa"]) is True  # needs backtracking: greedy longest-first fails
    assert can_break("goalspecial", ["go", "goal", "goals", "special"]) is True


def test_all_breaks_examples():
    assert all_breaks("catsanddog", ["cat", "cats", "and", "sand", "dog"]) == ["cat sand dog", "cats and dog"]
    assert all_breaks("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"]) == [
        "pine apple pen apple",
        "pine applepen apple",
        "pineapple pen apple",
    ]
    assert all_breaks("catsandog", ["cats", "dog", "sand", "and", "cat"]) == []
    assert all_breaks("", ["a"]) == [""]
    assert all_breaks("aa", ["a", "a"]) == ["a a"]  # duplicate words do not duplicate answers


def test_random_against_brute():
    rng = random.Random(74)
    for _ in range(300):
        words = list({"".join(rng.choice("ab") for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(0, 4))})
        s = "".join(rng.choice("ab") for _ in range(rng.randint(0, 10)))
        want = sorted(brute_all(s, words))
        assert can_break(s, words) == bool(want), (s, words)
        assert all_breaks(s, words) == want, (s, words)


def test_long_string_needs_dp():
    words = ["a" * k for k in range(1, 11)]
    with time_limit(1):
        assert can_break("a" * 400 + "b", words) is False
        assert can_break("a" * 400, words) is True
        assert can_break("ab" * 300, ["a", "b", "ab", "ba", "aba"]) is True


def test_all_breaks_prunes_dead_ends():
    # millions of ways to split the a's, but the trailing b kills every one: return [] fast
    words = ["a", "aa", "aaa", "aaaa"]
    with time_limit(1):
        assert all_breaks("a" * 40 + "b", words) == []
        assert len(all_breaks("a" * 12, words)) == 1490  # tetranacci: every split counts
