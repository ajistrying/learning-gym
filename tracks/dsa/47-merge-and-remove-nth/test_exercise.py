import inspect
import io
import random
import re
import signal
import tokenize
import tracemalloc
from contextlib import contextmanager

from exercise import from_list, merge_two_sorted, remove_nth_from_end, to_list


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: both functions are a single O(n) walk")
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


def peak_bytes(fn, *args):
    tracemalloc.start()
    try:
        fn(*args)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def nodes(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def test_pointers_only():
    for fn in (merge_two_sorted, remove_nth_from_end):
        src = code_only(inspect.getsource(fn))
        for banned in [r"\b(list|dict|sorted|tuple)\s*\(", r"\.\s*sort\s*\(", r"\[", r"\{"]:
            assert not re.search(banned, src), f"{fn.__name__}: splice nodes in place, O(1) extra space (found {banned!r})"


def test_merge_examples():
    assert to_list(merge_two_sorted(from_list([1, 2, 4]), from_list([1, 3, 4]))) == [1, 1, 2, 3, 4, 4]
    assert merge_two_sorted(None, None) is None
    assert to_list(merge_two_sorted(None, from_list([0]))) == [0]
    assert to_list(merge_two_sorted(from_list([5]), None)) == [5]
    assert to_list(merge_two_sorted(from_list([1, 2, 3]), from_list([4, 5]))) == [1, 2, 3, 4, 5]
    assert to_list(merge_two_sorted(from_list([4, 5]), from_list([1, 2, 3]))) == [1, 2, 3, 4, 5]
    assert to_list(merge_two_sorted(from_list([-3, 0]), from_list([-5, 0, 9]))) == [-5, -3, 0, 0, 9]


def test_merge_reuses_nodes_and_is_stable():
    a, b = from_list([1, 3, 3, 7]), from_list([2, 3, 8])
    a_nodes, b_nodes = nodes(a), nodes(b)
    out = nodes(merge_two_sorted(a, b))
    assert [x.val for x in out] == [1, 2, 3, 3, 3, 7, 8]
    expect = [a_nodes[0], b_nodes[0], a_nodes[1], a_nodes[2], b_nodes[1], a_nodes[3], b_nodes[2]]
    assert all(x is y for x, y in zip(out, expect)), "splice the original nodes; on equal values take from `a` first"


def test_merge_random():
    rng = random.Random(47)
    for _ in range(300):
        xs = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 10)))
        ys = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 10)))
        a, b = from_list(xs), from_list(ys)
        originals = {id(x) for x in nodes(a) + nodes(b)}
        out = nodes(merge_two_sorted(a, b))
        assert [x.val for x in out] == sorted(xs + ys), (xs, ys)
        assert {id(x) for x in out} == originals, "no new nodes"


def test_remove_examples():
    assert to_list(remove_nth_from_end(from_list([1, 2, 3, 4, 5]), 2)) == [1, 2, 3, 5]
    assert remove_nth_from_end(from_list([1]), 1) is None
    assert to_list(remove_nth_from_end(from_list([1, 2]), 1)) == [1]
    assert to_list(remove_nth_from_end(from_list([1, 2]), 2)) == [2]  # removing the head
    assert to_list(remove_nth_from_end(from_list([1, 2, 3]), 3)) == [2, 3]


def test_remove_random_keeps_other_nodes():
    rng = random.Random(48)
    for _ in range(300):
        xs = [rng.randint(0, 3) for _ in range(rng.randint(1, 15))]
        n = rng.randint(1, len(xs))
        head = from_list(xs)
        before = nodes(head)
        out = nodes(remove_nth_from_end(head, n))
        expect = before[: len(xs) - n] + before[len(xs) - n + 1 :]
        assert len(out) == len(expect) and all(x is y for x, y in zip(out, expect)), (xs, n)


def test_constant_extra_memory():
    m = 20_000
    for fn, args in [
        (merge_two_sorted, (from_list(range(0, 2 * m, 2)), from_list(range(1, 2 * m, 2)))),
        (remove_nth_from_end, (from_list(range(m)), m // 2)),
    ]:
        used = peak_bytes(fn, *args)
        assert used < 20_000, f"{fn.__name__} allocated {used} bytes: that is O(n) extra space"


def test_large_inputs_no_recursion():
    m = 100_000  # a recursive merge would need 200k stack frames: past Python's recursion limit
    a, b = from_list(range(0, 2 * m, 2)), from_list(range(1, 2 * m, 2))
    with time_limit(1.5):
        out = to_list(merge_two_sorted(a, b))
    assert out == list(range(2 * m))
    with time_limit(1.5):
        out = to_list(remove_nth_from_end(from_list(range(2 * m)), 2 * m))
    assert out[0] == 1 and len(out) == 2 * m - 1
