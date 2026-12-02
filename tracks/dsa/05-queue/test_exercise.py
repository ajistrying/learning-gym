import inspect
import io
import random
import re
import time
import tokenize

import pytest

import exercise
from exercise import RingBuffer, TwoStackQueue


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


def test_two_stack_fifo():
    q = TwoStackQueue()
    for x in (1, 2, 3):
        q.enqueue(x)
    assert q.dequeue() == 1 and q.peek() == 2
    q.enqueue(4)
    assert [q.dequeue() for _ in range(3)] == [2, 3, 4] and len(q) == 0
    with pytest.raises(IndexError):
        q.dequeue()
    with pytest.raises(IndexError):
        q.peek()


def test_two_stack_uses_only_stack_operations():
    src = code_only(inspect.getsource(exercise.TwoStackQueue))
    for banned in (r"pop\(0\)", r"insert\(", r"\bdeque\b"):
        assert not re.search(banned, src), f"don't use {banned}: build FIFO from two stacks"


def test_two_stack_matches_reference_and_is_fast():
    rng = random.Random(7)
    q, ref, head = TwoStackQueue(), [], 0
    start = time.perf_counter()
    for i in range(100_000):
        if len(ref) > head and rng.random() < 0.5:
            assert q.dequeue() == ref[head]
            head += 1
        else:
            q.enqueue(i)
            ref.append(i)
        assert len(q) == len(ref) - head
    assert time.perf_counter() - start < 1.5


def test_ring_buffer_basics_and_wraparound():
    r = RingBuffer(3)
    assert len(r) == 0 and not r.is_full()
    for x in "abc":
        r.enqueue(x)
    assert r.is_full()
    with pytest.raises(OverflowError):
        r.enqueue("d")
    assert r.dequeue() == "a"
    r.enqueue("d")  # wraps to slot 0
    assert [r.dequeue() for _ in range(3)] == ["b", "c", "d"]
    with pytest.raises(IndexError):
        r.dequeue()
    with pytest.raises(IndexError):
        r.peek()


def test_ring_buffer_block_never_resizes():
    r = RingBuffer(4)
    for i in range(50):
        r.enqueue(i)
        if len(r) == 4:
            assert r.peek() == i - 3
            r.dequeue()
        assert len(r._data) == 4


def test_ring_buffer_capacity_one():
    r = RingBuffer(1)
    r.enqueue(1)
    assert r.is_full() and r.dequeue() == 1 and not r.is_full()
    r.enqueue(2)
    assert r.peek() == 2
