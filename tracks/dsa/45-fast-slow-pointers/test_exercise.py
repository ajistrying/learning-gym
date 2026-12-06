import inspect
import io
import random
import re
import signal
import tokenize
import tracemalloc
from contextlib import contextmanager

import exercise
from exercise import ListNode, cycle_start, from_list, has_cycle, middle_node, to_list


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: fast and slow pointers are O(n)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def code_only(src):
    # drop comments and strings so "# no set() here" or a docstring doesn't trip the check
    toks = tokenize.generate_tokens(io.StringIO(src).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))


def peak_bytes(fn, *args):
    tracemalloc.start()
    try:
        fn(*args)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def nodes_of(head, n):
    out = []
    for _ in range(n):
        out.append(head)
        head = head.next
    return out


def snapshot(nodes):
    return [(id(x), x.val, id(x.next)) for x in nodes]


def test_no_visited_containers():
    for fn in (has_cycle, cycle_start, middle_node):
        src = code_only(inspect.getsource(fn))
        for banned in [r"\b(set|dict|list)\s*\(", r"\[", r"\{"]:
            assert not re.search(banned, src), f"{fn.__name__}: O(1) extra space, pointers only (found {banned!r})"


def test_has_cycle_examples():
    assert has_cycle(None) is False
    assert has_cycle(from_list([1])) is False
    assert has_cycle(from_list([1], pos=0)) is True  # a node pointing at itself
    assert has_cycle(from_list([1, 2])) is False
    assert has_cycle(from_list([1, 2], pos=0)) is True
    assert has_cycle(from_list([3, 2, 0, -4], pos=1)) is True
    assert has_cycle(from_list([3, 2, 0, -4])) is False


def test_cycle_start_examples():
    assert cycle_start(None) is None
    assert cycle_start(from_list([1, 2, 3])) is None
    head = from_list([3, 2, 0, -4], pos=1)
    assert cycle_start(head) is head.next
    head = from_list([1, 2], pos=0)
    assert cycle_start(head) is head
    head = from_list([7], pos=0)
    assert cycle_start(head) is head


def test_cycle_start_returns_the_node_not_a_copy():
    head = from_list([5, 5, 5, 5, 5, 5], pos=3)  # equal values: only identity tells nodes apart
    assert cycle_start(head) is nodes_of(head, 4)[3]


def test_cycle_random_all_positions():
    rng = random.Random(45)
    for _ in range(300):
        n = rng.randint(1, 30)
        pos = rng.randint(-1, n - 1)
        head = from_list([rng.randint(0, 3) for _ in range(n)], pos)
        nodes = nodes_of(head, n)
        before = snapshot(nodes)
        assert has_cycle(head) is (pos >= 0), (n, pos)
        got = cycle_start(head)
        assert got is (nodes[pos] if pos >= 0 else None), (n, pos)
        assert snapshot(nodes) == before, "do not modify the list (no re-pointing or value marking)"


def test_middle_node():
    assert middle_node(None) is None
    head = from_list([1])
    assert middle_node(head) is head
    head = from_list([1, 2, 3, 4, 5])
    assert middle_node(head) is head.next.next
    head = from_list([1, 2, 3, 4, 5, 6])  # even length: the SECOND middle
    assert to_list(middle_node(head)) == [4, 5, 6]
    head = from_list([1, 2])
    assert middle_node(head) is head.next


def test_middle_random_and_unmodified():
    rng = random.Random(46)
    for n in range(1, 60):
        head = from_list([rng.randint(0, 9) for _ in range(n)])
        nodes = nodes_of(head, n)
        before = snapshot(nodes)
        assert middle_node(head) is nodes[n // 2], n
        assert snapshot(nodes) == before


def test_constant_extra_memory():
    n = 20_000
    cyc = from_list(range(n), pos=n // 3)
    flat = from_list(range(n))
    budget = 20_000  # bytes; a visited set or a list of n node references needs far more
    for fn, head in [(has_cycle, cyc), (cycle_start, cyc), (has_cycle, flat), (middle_node, flat)]:
        used = peak_bytes(fn, head)
        assert used < budget, f"{fn.__name__} allocated {used} bytes for {n} nodes: that is O(n) extra space"


def test_large_inputs():
    n = 200_000
    head = from_list(range(n), pos=n - 1)  # long tail, tiny cycle
    with time_limit(1.5):
        assert cycle_start(head).val == n - 1
    head = from_list(range(n), pos=0)  # the whole list is the cycle
    with time_limit(1.5):
        assert cycle_start(head) is head
    with time_limit(1.5):
        assert middle_node(from_list(range(n))).val == n // 2
