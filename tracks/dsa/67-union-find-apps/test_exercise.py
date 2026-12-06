import random
import signal
from contextlib import contextmanager

from exercise import accounts_merge, count_components, redundant_connection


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


def bfs_components(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    seen, count = [False] * n, 0
    for s in range(n):
        if not seen[s]:
            count += 1
            seen[s] = True
            stack = [s]
            while stack:
                for v in adj[stack.pop()]:
                    if not seen[v]:
                        seen[v] = True
                        stack.append(v)
    return count


def norm(merged):
    return sorted((acc[0], tuple(acc[1:])) for acc in merged)


# --- count_components ------------------------------------------------------

def test_components_examples():
    assert count_components(5, [(0, 1), (1, 2), (3, 4)]) == 2
    assert count_components(5, [(0, 1), (1, 2), (2, 3), (3, 4)]) == 1
    assert count_components(3, []) == 3
    assert count_components(0, []) == 0


def test_components_self_loops_duplicates_and_cycles():
    assert count_components(4, [(0, 0), (1, 2), (2, 1), (1, 2), (0, 0)]) == 3
    assert count_components(4, [(0, 1), (1, 2), (2, 0), (3, 3)]) == 2


def test_components_random_against_bfs():
    rng = random.Random(67)
    for _ in range(200):
        n = rng.randint(1, 15)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 20))]
        assert count_components(n, edges) == bfs_components(n, edges)


def test_components_large():
    n = 200_000
    edges = [(i, i + 1) for i in range(0, n - 1) if i % 1000 != 999]
    random.Random(3).shuffle(edges)
    with time_limit(2, "union-find with path compression, near O(E)"):
        assert count_components(n, edges) == 200


# --- redundant_connection --------------------------------------------------

def test_redundant_examples():
    assert redundant_connection([(1, 2), (1, 3), (2, 3)]) == (2, 3)
    assert redundant_connection([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]) == (1, 4)


def test_redundant_returns_last_edge_of_the_cycle_in_input_order():
    # Cycle 2-3-4-2; its edges appear at positions 1, 3, 4: answer is the last of them.
    assert redundant_connection([(1, 2), (2, 3), (1, 5), (3, 4), (4, 2)]) == (4, 2)
    # Same cycle, different order: the closing edge changes.
    assert redundant_connection([(4, 2), (1, 2), (3, 4), (1, 5), (2, 3)]) == (2, 3)


def test_redundant_parallel_edge():
    assert redundant_connection([(1, 2), (2, 3), (2, 1)]) == (2, 1)


def test_redundant_random_against_brute_force():
    rng = random.Random(68)
    for _ in range(100):
        n = rng.randint(3, 12)
        nodes = list(range(1, n + 1))
        rng.shuffle(nodes)
        edges = [(nodes[i], nodes[rng.randrange(i)]) for i in range(1, n)]
        a, b = rng.sample(nodes, 2)
        edges.insert(rng.randrange(n), (a, b))
        expected = next(edges[i] for i in reversed(range(n))
                        if bfs_components(n + 1, edges[:i] + edges[i + 1:]) == 2)
        assert redundant_connection(edges) == expected


def test_redundant_large_with_cycle_first():
    # Removing edges from the back and re-checking connectivity is O(E^2) here.
    n = 60_000
    rng = random.Random(5)
    edges = [(1, 2), (2, 3), (3, 1)] + [(i, rng.randint(1, i - 1)) for i in range(4, n + 1)]
    with time_limit(2, "one pass of union-find: the first union that fails is the answer"):
        assert redundant_connection(edges) == (3, 1)


# --- accounts_merge --------------------------------------------------------

def test_accounts_example():
    accounts = [
        ["John", "johnsmith@mail.com", "john_newyork@mail.com"],
        ["John", "johnsmith@mail.com", "john00@mail.com"],
        ["Mary", "mary@mail.com"],
        ["John", "johnnybravo@mail.com"],
    ]
    assert norm(accounts_merge(accounts)) == norm([
        ["John", "john00@mail.com", "john_newyork@mail.com", "johnsmith@mail.com"],
        ["Mary", "mary@mail.com"],
        ["John", "johnnybravo@mail.com"],
    ])


def test_accounts_transitive_merge_and_duplicate_emails():
    accounts = [
        ["Ann", "a@x", "b@x"],
        ["Ann", "c@x", "d@x"],
        ["Ann", "b@x", "c@x", "b@x"],
        ["Bob", "z@x"],
        ["Bob", "z@x"],
    ]
    assert norm(accounts_merge(accounts)) == norm([["Ann", "a@x", "b@x", "c@x", "d@x"], ["Bob", "z@x"]])


def test_accounts_same_name_is_not_same_person():
    accounts = [["Sam", "s1@x"], ["Sam", "s2@x"], ["Sam", "s3@x", "s1@x"]]
    assert norm(accounts_merge(accounts)) == norm([["Sam", "s1@x", "s3@x"], ["Sam", "s2@x"]])


def test_accounts_emails_are_sorted_and_name_first():
    out = accounts_merge([["Zed", "b@x", "a@x", "c@x"]])
    assert out == [["Zed", "a@x", "b@x", "c@x"]]


def test_accounts_large_chain():
    # Account i shares an email with account i + 1: pairwise merging is quadratic.
    k = 30_000
    accounts = [["Chain", f"e{i}@x", f"e{i + 1}@x"] for i in range(k)]
    random.Random(4).shuffle(accounts)
    with time_limit(2.5, "union account indices through an email -> account map"):
        out = accounts_merge(accounts)
    assert len(out) == 1 and out[0][0] == "Chain"
    assert out[0][1:] == sorted(f"e{i}@x" for i in range(k + 1))
