import random
import signal
from contextlib import contextmanager

from exercise import group_anagrams


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: group with a dict, not pairwise comparisons")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def test_example():
    words = ["eat", "tea", "tan", "ate", "nat", "bat"]
    assert group_anagrams(words) == [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]


def test_edge_cases():
    assert group_anagrams([]) == []
    assert group_anagrams([""]) == [[""]]
    assert group_anagrams(["", "", "a"]) == [["", ""], ["a"]]
    assert group_anagrams(["ab", "Ba", "ba"]) == [["ab", "ba"], ["Ba"]]
    assert group_anagrams(["aab", "abb"]) == [["aab"], ["abb"]]  # same letters, different counts


def test_large_input():
    rng = random.Random(16)
    roots = ["".join(rng.choice("abcdefghij") for _ in range(8)) for _ in range(20_000)]
    words = []
    for _ in range(100_000):
        letters = list(rng.choice(roots))
        rng.shuffle(letters)
        words.append("".join(letters))
    with time_limit(2):
        groups = group_anagrams(words)
    assert sum(len(g) for g in groups) == len(words)
    keys = ["".join(sorted(g[0])) for g in groups]
    assert len(keys) == len(set(keys))
    assert all(sorted(w) == sorted(g[0]) for g in groups[:500] for w in g)
