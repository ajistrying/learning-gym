import inspect
import io
import random
import re
import signal
import tokenize
import tracemalloc
from contextlib import contextmanager

from exercise import RandomNode, copy_random_list, from_list, from_pairs, reorder_list, to_list, to_pairs


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: a few O(n) passes are enough")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no dict here" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def peak_bytes(fn, *args):
    tracemalloc.start()
    try:
        keep = fn(*args)  # the result stays alive while we read the peak
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
        del keep


def nodes(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def ref_reorder(xs):
    out, i, j = [], 0, len(xs) - 1
    while i <= j:
        out.append(xs[i])
        if i != j:
            out.append(xs[j])
        i, j = i + 1, j - 1
    return out


def test_no_side_containers():
    for fn in (reorder_list, copy_random_list):
        src = code_only(inspect.getsource(fn))
        for banned in [r"\b(list|dict|tuple|reversed|id)\s*\(", r"\[", r"\{"]:
            assert not re.search(banned, src), f"{fn.__name__}: O(1) extra space, pointers only (found {banned!r})"


def test_reorder_examples():
    for xs, want in [
        ([1, 2, 3, 4], [1, 4, 2, 3]),
        ([1, 2, 3, 4, 5], [1, 5, 2, 4, 3]),
        ([1], [1]),
        ([1, 2], [1, 2]),
        ([1, 2, 3], [1, 3, 2]),
    ]:
        head = from_list(xs)
        assert reorder_list(head) is None, "reorder in place and return None"
        assert to_list(head) == want, xs
    reorder_list(None)


def test_reorder_random_reuses_nodes():
    for n in range(1, 40):
        head = from_list(range(n))
        before = nodes(head)
        reorder_list(head)
        after = nodes(head)
        assert [x.val for x in after] == ref_reorder(list(range(n))), n
        assert all(a is before[a.val] for a in after), "re-point the original nodes, don't overwrite values"


def test_copy_examples():
    for pairs in [
        [(7, None), (13, 0), (11, 4), (10, 2), (1, 0)],
        [(1, 1), (2, 1)],
        [(3, None), (3, 0), (3, None)],
        [(5, 0)],
    ]:
        head = from_pairs(pairs)
        copy = copy_random_list(head)
        assert to_pairs(copy) == pairs
    assert copy_random_list(None) is None


def test_copy_is_deep_and_original_restored():
    rng = random.Random(49)
    for _ in range(200):
        n = rng.randint(1, 15)
        pairs = [(rng.randint(0, 3), rng.choice([None, rng.randrange(n)])) for _ in range(n)]
        head = from_pairs(pairs)
        orig = nodes(head)
        orig_links = [(x.next, x.random, x.val) for x in orig]
        copy = copy_random_list(head)
        assert to_pairs(copy) == pairs, pairs
        new = nodes(copy)
        ids = {id(x) for x in orig}
        assert all(isinstance(x, RandomNode) and id(x) not in ids for x in new), "the copy must use new nodes"
        assert all(x.random is None or id(x.random) not in ids for x in new), "copy.random must point into the copy"
        assert [(x.next, x.random, x.val) for x in orig] == orig_links, "restore the original list's pointers"


def build_chain(n):
    head = None
    for _ in range(n):
        head = RandomNode(None, head)  # a copy shares the original's val objects, so allocate none here
    return head


def test_constant_extra_memory():
    n = 20_000
    head = from_list(range(n))
    used = peak_bytes(reorder_list, head)
    assert used < 20_000, f"reorder_list allocated {used} bytes: that is O(n) extra space"
    baseline = peak_bytes(build_chain, n)  # what the n copied nodes alone cost
    src = from_pairs([(i, (i * 7919) % n) for i in range(n)])
    used = peak_bytes(copy_random_list, src)
    assert used < 1.25 * baseline + 20_000, (
        f"copy_random_list used {used} bytes vs {baseline} for the copies themselves: "
        "an old->new hash map is O(n) EXTRA space; weave the copies into the list instead"
    )


def test_large_inputs():
    n = 200_000
    head = from_list(range(n))
    with time_limit(1.5):
        reorder_list(head)
    out = to_list(head)
    assert out[:4] == [0, n - 1, 1, n - 2] and len(out) == n
    src = from_pairs([(i, n - 1 - i) for i in range(n)])
    with time_limit(1.5):
        copy = copy_random_list(src)
    assert copy.val == 0 and copy.random.val == n - 1 and copy.random is not src.random
