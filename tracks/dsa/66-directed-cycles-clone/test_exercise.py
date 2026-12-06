import random
import signal
from contextlib import contextmanager

from exercise import Node, clone_graph, find_cycle, has_cycle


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


def kahn_has_cycle(n, edges):
    indeg = [0] * n
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    ready = [u for u in range(n) if indeg[u] == 0]
    seen = 0
    while ready:
        u = ready.pop()
        seen += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
    return seen < n


def assert_is_cycle(edges, cycle):
    assert cycle, "expected a cycle, got None or []"
    assert len(set(cycle)) == len(cycle), f"a simple cycle repeats no node: {cycle}"
    have = set(edges)
    for a, b in zip(cycle, cycle[1:] + cycle[:1]):
        assert (a, b) in have, f"{cycle} uses edge {a}->{b}, which does not exist"


# --- cycle detection -------------------------------------------------------

def test_examples():
    assert has_cycle(3, [(0, 1), (1, 2), (2, 0)])
    assert not has_cycle(3, [(0, 1), (1, 2), (0, 2)])
    assert_is_cycle([(0, 1), (1, 2), (2, 0)], find_cycle(3, [(0, 1), (1, 2), (2, 0)]))
    assert find_cycle(3, [(0, 1), (1, 2)]) is None
    assert find_cycle(0, []) is None and not has_cycle(0, [])


def test_self_loop_and_two_cycle():
    assert find_cycle(2, [(1, 1)]) == [1]
    assert_is_cycle([(0, 1), (1, 0)], find_cycle(2, [(0, 1), (1, 0)]))


def test_diamond_is_not_a_cycle():
    # A plain "visited" set reports a cycle here: 3 is reached twice, but via a DAG.
    edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
    assert not has_cycle(4, edges)
    assert find_cycle(4, edges) is None


def test_cross_edge_into_finished_component():
    # 2 -> 0 points into a fully explored (black) region: no cycle.
    assert not has_cycle(3, [(0, 1), (2, 0), (2, 1)])


def test_cycle_hidden_in_a_later_component_with_duplicates():
    edges = [(0, 1), (0, 1), (2, 3), (3, 4), (4, 5), (5, 3), (6, 5)]
    assert_is_cycle(edges, find_cycle(7, edges))
    cycle = find_cycle(7, edges)
    assert sorted(cycle) == [3, 4, 5]


def test_random_against_kahn():
    rng = random.Random(66)
    for _ in range(300):
        n = rng.randint(1, 9)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 14))]
        expected = kahn_has_cycle(n, edges)
        assert has_cycle(n, edges) == expected, (n, edges)
        cycle = find_cycle(n, edges)
        if expected:
            assert_is_cycle(edges, cycle)
        else:
            assert cycle is None


def test_long_chain_needs_iterative_linear_dfs():
    n = 100_000
    chain = [(i, i + 1) for i in range(n - 1)]
    random.Random(1).shuffle(chain)
    with time_limit(2.5, "use one O(V + E) iterative DFS (no recursion, no restart per node)"):
        assert not has_cycle(n, chain)
        cycle = find_cycle(n, chain + [(n - 1, 0)])
    assert len(cycle) == n
    assert_is_cycle(chain + [(n - 1, 0)], cycle)


def test_many_dags_sharing_a_sink_is_linear():
    # Every node points at the next 3: a "DFS from every node" approach is quadratic.
    n = 30_000
    edges = [(i, j) for i in range(n) for j in range(i + 1, min(n, i + 4))]
    with time_limit(2, "never re-explore a BLACK node"):
        assert not has_cycle(n, edges)


# --- clone graph -----------------------------------------------------------

def build(n, edges, vals=None):
    nodes = [Node(vals[i] if vals else i) for i in range(n)]
    for u, v in edges:
        nodes[u].neighbors.append(nodes[v])
    return nodes


def walk(start):
    """All nodes reachable from start (iterative)."""
    seen, stack = {id(start): start}, [start]
    while stack:
        for v in stack.pop().neighbors:
            if id(v) not in seen:
                seen[id(v)] = v
                stack.append(v)
    return list(seen.values())


def assert_isomorphic_copy(orig, copy):
    originals = {id(x) for x in walk(orig)}
    mapping = {}
    stack = [(orig, copy)]
    while stack:
        a, b = stack.pop()
        if id(a) in mapping:
            assert mapping[id(a)] is b, "one original node must map to exactly one clone"
            continue
        assert id(b) not in originals, "the clone must not reuse original nodes"
        assert a.val == b.val
        assert len(a.neighbors) == len(b.neighbors), "keep every neighbor, in order"
        mapping[id(a)] = b
        stack.extend(zip(a.neighbors, b.neighbors))


def test_clone_none_and_single():
    assert clone_graph(None) is None
    a = Node(7)
    c = clone_graph(a)
    assert c is not a and c.val == 7 and c.neighbors == []


def test_clone_undirected_square():
    nodes = build(4, [(0, 1), (0, 3), (1, 0), (1, 2), (2, 1), (2, 3), (3, 0), (3, 2)], vals=[1, 2, 3, 4])
    c = clone_graph(nodes[0])
    assert_isomorphic_copy(nodes[0], c)
    assert [x.val for x in c.neighbors] == [2, 4]
    assert c.neighbors[0].neighbors[0] is c, "1's neighbor 2 must point back at the clone of 1"


def test_clone_self_loop_duplicate_values_and_shared_nodes():
    # Values repeat, so a dict keyed by val is wrong: key by the node itself.
    nodes = build(4, [(0, 0), (0, 1), (0, 2), (1, 3), (2, 3), (3, 0)], vals=[5, 5, 5, 5])
    c = clone_graph(nodes[0])
    assert_isomorphic_copy(nodes[0], c)
    assert c.neighbors[0] is c
    assert c.neighbors[1].neighbors[0] is c.neighbors[2].neighbors[0], "the shared node 3 is cloned once"
    assert len(walk(c)) == 4


def test_clone_does_not_touch_the_original():
    nodes = build(3, [(0, 1), (1, 2), (2, 0)])
    clone_graph(nodes[0])
    assert [len(x.neighbors) for x in nodes] == [1, 1, 1]
    assert nodes[0].neighbors[0] is nodes[1]


def test_clone_long_cycle_needs_iteration():
    n = 50_000
    nodes = build(n, [(i, (i + 1) % n) for i in range(n)])
    with time_limit(2, "iterate with a stack/queue and a dict, O(V + E)"):
        c = clone_graph(nodes[0])
    assert_isomorphic_copy(nodes[0], c)
