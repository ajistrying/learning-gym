import inspect
import io
import random
import re
import signal
import tokenize
import tracemalloc
from contextlib import contextmanager

from exercise import from_list, reverse_between, reverse_k_group, to_list


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: each node should be re-pointed O(1) times")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no list() here" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def peak_bytes(fn, *args):
    tracemalloc.start()
    try:
        fn(*args)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def run(fn, values, *args):
    """Call fn on a fresh list; check it rewired the SAME nodes (no new nodes, no value swapping)."""
    head = from_list(values)
    owner = {}
    node = head
    while node is not None:
        owner[id(node)] = (node, node.val)
        node = node.next
    out, node, seen = [], fn(head, *args), 0
    while node is not None:
        seen += 1
        assert seen <= len(values), "the result has a cycle or extra nodes"
        assert id(node) in owner and owner[id(node)][0] is node, "reuse the original nodes, don't create new ones"
        assert node.val == owner[id(node)][1], "move nodes by re-pointing .next, don't overwrite .val"
        out.append(node.val)
        node = node.next
    assert len(out) == len(values), "nodes were lost"
    return out


def ref_between(xs, l, r):
    return xs[: l - 1] + xs[l - 1 : r][::-1] + xs[r:]


def ref_k(xs, k):
    out = []
    for i in range(0, len(xs), k):
        chunk = xs[i : i + k]
        out += chunk[::-1] if len(chunk) == k else chunk
    return out


def test_pointer_surgery_only():
    for fn in (reverse_between, reverse_k_group):
        src = code_only(inspect.getsource(fn))
        for banned in [r"\b(list|dict|tuple|reversed)\s*\(", r"\[", r"\{"]:
            assert not re.search(banned, src), f"{fn.__name__}: re-point nodes in place, O(1) extra space (found {banned!r})"


def test_reverse_between_examples():
    assert run(reverse_between, [1, 2, 3, 4, 5], 2, 4) == [1, 4, 3, 2, 5]
    assert run(reverse_between, [5], 1, 1) == [5]
    assert run(reverse_between, [1, 2, 3], 1, 3) == [3, 2, 1]  # the head changes
    assert run(reverse_between, [1, 2, 3], 1, 2) == [2, 1, 3]
    assert run(reverse_between, [1, 2, 3], 2, 3) == [1, 3, 2]  # through the tail
    assert run(reverse_between, [1, 2, 3], 2, 2) == [1, 2, 3]


def test_reverse_between_random():
    rng = random.Random(46)
    for _ in range(300):
        n = rng.randint(1, 15)
        xs = [rng.randint(0, 5) for _ in range(n)]
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        assert run(reverse_between, xs, l, r) == ref_between(xs, l, r), (xs, l, r)


def test_reverse_k_group_examples():
    assert run(reverse_k_group, [1, 2, 3, 4, 5], 2) == [2, 1, 4, 3, 5]
    assert run(reverse_k_group, [1, 2, 3, 4, 5], 3) == [3, 2, 1, 4, 5]
    assert run(reverse_k_group, [1, 2, 3, 4, 5], 1) == [1, 2, 3, 4, 5]
    assert run(reverse_k_group, [1, 2, 3, 4, 5], 5) == [5, 4, 3, 2, 1]
    assert run(reverse_k_group, [1, 2, 3, 4, 5], 6) == [1, 2, 3, 4, 5]  # one short group: untouched
    assert run(reverse_k_group, [1, 2, 3, 4, 5, 6], 3) == [3, 2, 1, 6, 5, 4]
    assert reverse_k_group(None, 2) is None


def test_reverse_k_group_random():
    rng = random.Random(47)
    for _ in range(300):
        xs = [rng.randint(0, 9) for _ in range(rng.randint(0, 20))]
        k = rng.randint(1, 7)
        assert run(reverse_k_group, xs, k) == ref_k(xs, k), (xs, k)


def test_constant_extra_memory():
    n = 20_000
    for fn, args in [(reverse_between, (2, n - 1)), (reverse_k_group, (3,)), (reverse_k_group, (n,))]:
        head = from_list(range(n))
        used = peak_bytes(fn, head, *args)
        assert used < 20_000, f"{fn.__name__} allocated {used} bytes for {n} nodes: that is O(n) extra space"


def test_large_inputs():
    n = 200_000
    with time_limit(1.5):
        out = to_list(reverse_between(from_list(range(n)), 1, n))
    assert out[0] == n - 1 and out[-1] == 0
    for k in (2, 7, n // 2, n):
        with time_limit(1.5):
            out = to_list(reverse_k_group(from_list(range(n)), k))
        assert out[:k] == list(range(k - 1, -1, -1)) and len(out) == n
