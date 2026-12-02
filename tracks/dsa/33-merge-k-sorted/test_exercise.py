import inspect
import io
import random
import re
import signal
import tokenize
from contextlib import contextmanager

import exercise
from exercise import merge_k_sorted


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: use a heap of the k list heads")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no sorted() here" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def test_no_shortcuts():
    src = code_only(inspect.getsource(exercise))
    for banned in [r"\bsorted\s*\(", r"\.\s*sort\s*\(", r"heapq\s*\.\s*merge\b", r"from\s+heapq\s+import[^\n]*\bmerge\b"]:
        assert not re.search(banned, src), f"merge with a heap, not {banned!r}"


def test_examples():
    assert merge_k_sorted([[1, 4, 7], [2, 5, 8], [0, 9]]) == [0, 1, 2, 4, 5, 7, 8, 9]
    assert merge_k_sorted([]) == []
    assert merge_k_sorted([[], []]) == []
    assert merge_k_sorted([[3]]) == [3]
    assert merge_k_sorted([[1, 1], [1], []]) == [1, 1, 1]


def test_ties_prefer_earlier_lists():
    out = merge_k_sorted([[(1, "first")], [(1, "second")], [(0, "zero")]])
    assert out == [(0, "zero"), (1, "first"), (1, "second")]


def test_random():
    rng = random.Random(22)
    for _ in range(100):
        lists = [sorted(rng.randint(0, 30) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(0, 6))]
        assert merge_k_sorted(lists) == sorted(x for l in lists for x in l)


def test_many_lists():
    rng = random.Random(23)
    lists = [sorted(rng.randint(0, 10**6) for _ in range(200)) for _ in range(1000)]
    with time_limit(2):
        out = merge_k_sorted(lists)
    assert len(out) == 200_000 and all(out[i] <= out[i + 1] for i in range(len(out) - 1))
