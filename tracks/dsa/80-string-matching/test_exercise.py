import inspect
import io
import random
import re
import signal
import tokenize
from contextlib import contextmanager

import pytest

import exercise
from exercise import kmp_search, longest_repeated_substring, prefix_function, rabin_karp_search


def code_only(src):
    """src with comments and string literals blanked, so the ban scan ignores prose and docstrings."""
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    chars = list(src)
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type in (tokenize.COMMENT, tokenize.STRING, tokenize.FSTRING_MIDDLE):
            for i in range(starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]):
                if chars[i] != "\n":
                    chars[i] = " "
    return "".join(chars)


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


def brute_pi(s):
    return [max(k for k in range(i + 1) if s[:k] == s[i - k + 1:i + 1] and k <= i) for i in range(len(s))]


def brute_find(text, pattern):
    return [i for i in range(len(text) - len(pattern) + 1) if text[i:i + len(pattern)] == pattern]


SEARCHERS = [kmp_search, rabin_karp_search]


def test_no_builtin_search():
    code = code_only(inspect.getsource(exercise))
    assert not re.search(r"\.(r?find|r?index|startswith|endswith|count)\(", code), \
        "write the matcher yourself: no str.find/index/startswith/count"
    assert not re.search(r"\bimport\s+re\b|\bre\.", code), "no regular expressions"


def test_prefix_function_examples():
    assert prefix_function("") == []
    assert prefix_function("a") == [0]
    assert prefix_function("abcabcd") == [0, 0, 0, 1, 2, 3, 0]
    assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
    assert prefix_function("aaaa") == [0, 1, 2, 3]


def test_prefix_function_random():
    rng = random.Random(80)
    for _ in range(200):
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 14)))
        assert prefix_function(s) == brute_pi(s), s


@pytest.mark.parametrize("search", SEARCHERS)
def test_examples(search):
    assert search("abracadabra", "abra") == [0, 7]
    assert search("aaaaa", "aa") == [0, 1, 2, 3]  # overlapping matches count
    assert search("hello", "xyz") == []
    assert search("ab", "abc") == []
    assert search("needle", "needle") == [0]
    assert search("café café", "fé") == [2, 7]


@pytest.mark.parametrize("search", SEARCHERS)
def test_random_against_brute_force(search):
    rng = random.Random(8)
    for _ in range(300):
        text = "".join(rng.choice("abc") for _ in range(rng.randint(0, 40)))
        pattern = "".join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
        assert search(text, pattern) == brute_find(text, pattern), (text, pattern)


def test_rabin_karp_verifies_hash_matches():
    text = "the cat sat on the mat with a hat"
    # a tiny modulus makes many windows collide with the pattern's hash; mod=1 makes them all collide
    for base, mod in [(256, 7), (31, 2), (10, 1)]:
        assert rabin_karp_search(text, "at", base, mod) == brute_find(text, "at")
        assert rabin_karp_search(text, "mat", base, mod) == [19]
        assert rabin_karp_search(text, "dog", base, mod) == []


@pytest.mark.parametrize("search", SEARCHERS)
def test_linear_time_on_adversarial_input(search):
    text = "a" * 1_000_000
    pattern = "a" * 50_000 + "b" + "a" * 49_999  # almost matches everywhere: window compares cost O(n * m)
    with time_limit(1, "this should be O(n + m); comparing every window costs O(n * m)"):
        assert search(text, pattern) == []
        assert len(search("ab" * 100_000, "abab")) == 99_999


class TestStretchLongestRepeat:
    @pytest.fixture(autouse=True)
    def _skip_until_attempted(self):
        try:
            longest_repeated_substring("aa")
        except NotImplementedError:
            pytest.skip("stretch: implement longest_repeated_substring to run these")

    @staticmethod
    def occurs_twice(s, t):
        first = s.find(t)
        return first != -1 and s.find(t, first + 1) != -1

    def test_examples(self):
        assert longest_repeated_substring("") == ""
        assert longest_repeated_substring("abc") == ""
        assert longest_repeated_substring("banana") == "ana"  # overlapping occurrences are fine
        assert longest_repeated_substring("aaaa") == "aaa"
        got = longest_repeated_substring("abcxyzabcpqrxyz")
        assert len(got) == 3 and self.occurs_twice("abcxyzabcpqrxyz", got)

    def test_large(self):
        rng = random.Random(4)
        chunk = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(400))
        noise = [rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(30_000)]
        s = "".join(noise[:9_000]) + "#" + chunk + "!" + "".join(noise[9_000:20_000]) + "%" + chunk + "&" + "".join(noise[20_000:])
        with time_limit(2, "binary search the length and check each length with a rolling hash: O(n log n)"):
            got = longest_repeated_substring(s)
        assert got == chunk
