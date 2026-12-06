import inspect
import io
import re
import tokenize

import pytest

import exercise
from exercise import BloomFilter, CountingBloomFilter, optimal_params

MEMBERS = [f"url:https://example.com/page/{i}" for i in range(10_000)]
OTHERS = [f"url:https://example.org/other/{i}" for i in range(30_000)]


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


def fp_rate(f):
    return sum(x in f for x in OTHERS) / len(OTHERS)


def test_no_builtin_hash():
    src = code_only(inspect.getsource(exercise))
    assert not re.search(r"(?<![\w.])hash\(", src), "built-in hash() is salted per process; use hashlib"


@pytest.mark.parametrize("n,p,expected", [(1000, 0.01, (9586, 7)), (1_000_000, 0.001, (14377588, 10)), (100, 0.5, (145, 1))])
def test_optimal_params(n, p, expected):
    assert optimal_params(n, p) == expected


def test_optimal_params_rejects_nonsense():
    for n, p in [(0, 0.01), (10, 0), (10, 1), (10, 1.5)]:
        with pytest.raises(ValueError):
            optimal_params(n, p)


def test_sized_from_params_and_bit_packed():
    f = BloomFilter(1000, 0.01)
    assert (f.m, f.k) == (9586, 7)
    assert isinstance(f.bits, bytearray) and len(f.bits) == (9586 + 7) // 8


def test_indexes_are_k_valid_deterministic_slots():
    f = BloomFilter(1000, 0.01)
    idx = f._indexes("hello")
    assert len(idx) == f.k and all(0 <= i < f.m for i in idx)
    assert idx == BloomFilter(1000, 0.01)._indexes("hello")
    assert len(set(idx)) > 1, "the k indexes should not all collapse onto one slot"


def test_empty_filter_contains_nothing():
    f = BloomFilter(100, 0.01)
    assert not any(x in f for x in MEMBERS[:100])


def test_no_false_negatives():
    f = BloomFilter(len(MEMBERS), 0.01)
    for x in MEMBERS:
        f.add(x)
    assert all(x in f for x in MEMBERS)


@pytest.mark.parametrize("p", [0.05, 0.01])
def test_false_positive_rate_near_target(p):
    f = BloomFilter(len(MEMBERS), p)
    for x in MEMBERS:
        f.add(x)
    rate = fp_rate(f)
    assert p / 2 < rate < p * 1.6, f"target {p}, measured {rate:.4f}"


def test_overfilling_degrades_gracefully():
    f = BloomFilter(2_000, 0.01)  # sized for 2k, given 10k
    for x in MEMBERS:
        f.add(x)
    assert all(x in f for x in MEMBERS)  # still never a false negative
    assert fp_rate(f) > 0.2  # but the FP rate blows up


def counting_or_skip(*args):
    try:
        return CountingBloomFilter(*args)
    except NotImplementedError:
        pytest.skip("stretch: CountingBloomFilter not implemented yet")


def test_counting_add_remove():
    f = counting_or_skip(1000, 0.01)
    for x in MEMBERS[:1000]:
        f.add(x)
    for x in MEMBERS[:500]:
        f.remove(x)
    assert all(x in f for x in MEMBERS[500:1000])
    assert sum(x in f for x in MEMBERS[:500]) < 25  # removed ones are (almost always) gone


def test_counting_duplicates_need_two_removes():
    f = counting_or_skip(100, 0.01)
    f.add("a")
    f.add("a")
    f.remove("a")
    assert "a" in f
    f.remove("a")
    assert "a" not in f


def test_counting_remove_of_definitely_absent_raises():
    f = counting_or_skip(100, 0.01)
    f.add("a")
    with pytest.raises(KeyError):
        f.remove("never-added")
    assert "a" in f
