import inspect
import io
import math
import random
import re
import tokenize
from collections import Counter

import pytest

import exercise
from exercise import CountMinSketch, TopK

HEAVY = {"/home": 2000, "/search": 1500, "/cart": 1200, "/login": 1000, "/api/v1/feed": 800,
         "/about": 600, "/help": 500, "/jobs": 400}


def make_stream(seed=7):
    rng = random.Random(seed)
    stream = [item for item, c in HEAVY.items() for _ in range(c)]
    for i in range(30_000):
        stream += [f"/product/{i}"] * rng.randint(1, 3)
    rng.shuffle(stream)
    return stream


STREAM = make_stream()
TRUE = Counter(STREAM)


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


def test_no_builtin_hash():
    src = code_only(inspect.getsource(exercise))
    assert not re.search(r"(?<![\w.])hash\(", src), "built-in hash() is salted per process; use hashlib"


def test_from_error_sizes_the_table():
    s = CountMinSketch.from_error(0.01, 0.01)
    assert (s.width, s.depth) == (272, 5)
    assert len(s.table) == 5 and all(len(row) == 272 for row in s.table)
    s = CountMinSketch.from_error(0.001, 0.05)
    assert (s.width, s.depth) == (2719, 3)


def test_exact_when_items_do_not_collide():
    s = CountMinSketch(10_000, 4)
    s.add("a", 5)
    s.add("b")
    s.add("a")
    assert (s.estimate("a"), s.estimate("b"), s.estimate("zzz")) == (6, 1, 0)
    assert s.total == 7


def test_rejects_bad_arguments():
    with pytest.raises(ValueError):
        CountMinSketch(0, 3)
    with pytest.raises(ValueError):
        CountMinSketch(10, 3).add("x", -1)


def test_never_underestimates():
    s = CountMinSketch(200, 4)  # deliberately tiny: lots of collisions
    for x in STREAM:
        s.add(x)
    assert s.total == len(STREAM)
    assert all(s.estimate(item) >= c for item, c in TRUE.items())


def test_error_bound_holds():
    eps, delta = 0.001, 0.01
    s = CountMinSketch.from_error(eps, delta)
    for x in STREAM:
        s.add(x)
    bound = eps * s.total
    bad = sum(s.estimate(item) - c > bound for item, c in TRUE.items())
    assert bad / len(TRUE) <= delta


def test_more_width_means_less_error():
    def mean_error(width):
        s = CountMinSketch(width, 4)
        for item, c in TRUE.items():
            s.add(item, c)
        return sum(s.estimate(item) - c for item, c in TRUE.items()) / len(TRUE)
    assert mean_error(4000) < mean_error(1000) < mean_error(250)


def test_topk_small_exact_example():
    t = TopK(2, width=1000, depth=4)
    for x in "abacabcdd":  # a:3 b:2 c:2 d:2
        t.add(x)
    assert t.top() == [("a", 3), ("b", 2)]  # ties broken by item name


def test_topk_finds_the_heavy_hitters():
    t = TopK(5, width=2000, depth=5)
    for x in STREAM:
        t.add(x)
    top = t.top()
    assert [item for item, _ in top] == ["/home", "/search", "/cart", "/login", "/api/v1/feed"]
    bound = math.e / 2000 * len(STREAM)
    for item, est in top:
        assert TRUE[item] <= est <= TRUE[item] + bound


def test_topk_keeps_only_k_items():
    t = TopK(3, width=2000, depth=5)
    for x in STREAM[:20_000]:
        t.add(x)
    assert len(t.top()) == 3
    for name, v in vars(t).items():
        if isinstance(v, (dict, list, set, tuple)):
            assert len(v) <= 3, f"TopK.{name} holds {len(v)} entries: only the sketch may see every item"
