import inspect
import io
import random
import re
import signal
import tokenize
import tracemalloc
from contextlib import contextmanager

import exercise
from exercise import count_bits, is_power_of_two, lowest_set_bit, reverse_bits, single_number, subsets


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


def test_no_string_or_library_shortcuts():
    code = code_only(inspect.getsource(exercise))
    for banned in [r"\bbin\(", r"\bformat\(", r"bit_count", r"bit_length", r"itertools", r"combinations", r"Counter", r"\bstr\(", r"\[::-1\]"]:
        assert not re.search(banned, code), f"do it with bit operators: `{banned}` is off limits here"


def test_single_number():
    assert single_number([4, 1, 2, 1, 2]) == 4
    assert single_number([7]) == 7
    assert single_number([-3, 5, 5]) == -3
    assert single_number([0, 9, 9]) == 0


def test_single_number_uses_constant_memory():
    rng = random.Random(81)
    vals = rng.sample(range(10**9), 100_000)
    nums = vals + vals + [123_456_789_012]
    rng.shuffle(nums)
    tracemalloc.start()
    try:
        got = single_number(nums)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert got == 123_456_789_012
    assert peak < 64_000, f"used {peak} bytes: no set/dict/sorted copy needed, O(1) extra space"


def test_count_bits():
    assert count_bits(0) == [0]
    assert count_bits(5) == [0, 1, 1, 2, 1, 2]
    assert count_bits(16)[-1] == 1 and count_bits(15)[-1] == 4
    bits = count_bits(1000)
    assert all(bits[i] == bin(i).count("1") for i in range(1001))


def test_count_bits_is_linear():
    with time_limit(0.3, "use bits[i >> 1] (or bits[i & (i - 1)]): O(1) per number, not a loop over its bits"):
        bits = count_bits(1_000_000)
    assert len(bits) == 1_000_001 and bits[(1 << 19) - 1] == 19 and bits[1 << 19] == 1


def test_is_power_of_two():
    assert [n for n in range(-4, 70) if is_power_of_two(n)] == [1, 2, 4, 8, 16, 32, 64]
    assert is_power_of_two(1 << 100) and not is_power_of_two((1 << 100) + 1)
    assert is_power_of_two(0) is False


def test_lowest_set_bit():
    assert lowest_set_bit(12) == 4
    assert lowest_set_bit(1) == 1
    assert lowest_set_bit(0) == 0
    assert lowest_set_bit(0b101000) == 0b1000
    assert lowest_set_bit(1 << 70) == 1 << 70


def test_subsets_in_mask_order():
    assert subsets([]) == [[]]
    assert subsets(["a"]) == [[], ["a"]]
    assert subsets([1, 2, 3]) == [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]
    out = subsets(list(range(10)))
    assert len(out) == 1024 and out[0b1000000101] == [0, 2, 9]


def test_reverse_bits():
    assert reverse_bits(1) == 1 << 31
    assert reverse_bits(0b1011, width=4) == 0b1101
    assert reverse_bits(0b00000001, width=8) == 0b10000000
    assert reverse_bits(43261596) == 964176192
    assert reverse_bits(0xFFFFFFFF) == 0xFFFFFFFF
    assert reverse_bits(0) == 0
    assert reverse_bits(1, width=64) == 1 << 63
    rng = random.Random(2)
    for _ in range(100):
        n = rng.getrandbits(32)
        assert reverse_bits(reverse_bits(n)) == n
