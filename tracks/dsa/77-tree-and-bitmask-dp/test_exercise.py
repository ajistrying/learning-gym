import random
import signal
from contextlib import contextmanager
from itertools import permutations

from exercise import TreeNode, min_assignment_cost, rob_tree


@contextmanager
def time_limit(seconds):
    def boom(*_):
        raise TimeoutError(f"took more than {seconds}s: memoize per node (return a pair) / per bitmask, not per path or permutation")
    old = signal.signal(signal.SIGALRM, boom)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def build(level_order):
    """LeetCode-style level order with None for missing children."""
    if not level_order:
        return None
    nodes = [None if v is None else TreeNode(v) for v in level_order]
    kids = iter(nodes[1:])
    for node in nodes:
        if node is not None:
            node.left, node.right = next(kids, None), next(kids, None)
    return nodes[0]


def complete_tree(depth, rng):
    if depth == 0:
        return None
    return TreeNode(rng.randint(0, 100), complete_tree(depth - 1, rng), complete_tree(depth - 1, rng))


def brute_rob(root):
    nodes, parent = [], {}
    stack = [(root, None)]
    while stack:
        node, par = stack.pop()
        if node is not None:
            parent[len(nodes)] = par
            nodes.append(node)
            stack += [(node.left, len(nodes) - 1), (node.right, len(nodes) - 1)]
    best = 0
    for pick in range(1 << len(nodes)):
        if all(not (pick >> i & 1 and parent[i] is not None and pick >> parent[i] & 1) for i in range(len(nodes))):
            best = max(best, sum(nodes[i].val for i in range(len(nodes)) if pick >> i & 1))
    return best


def brute_assign(cost):
    return min((sum(cost[i][t] for i, t in enumerate(p)) for p in permutations(range(len(cost)))), default=0)


def test_rob_tree_examples():
    assert rob_tree(build([3, 2, 3, None, 3, None, 1])) == 7  # 3 + 3 + 1
    assert rob_tree(build([3, 4, 5, 1, 3, None, 1])) == 9  # 4 + 5
    assert rob_tree(None) == 0
    assert rob_tree(TreeNode(5)) == 5
    # skipping a node does not force robbing its children: best is 4 + 3 (root and a grandchild)
    assert rob_tree(build([4, 1, None, 2, None, 3])) == 7


def test_rob_tree_random_against_brute():
    rng = random.Random(77)
    for _ in range(150):
        vals = [rng.randint(0, 9) if rng.random() < 0.8 else None for _ in range(rng.randint(1, 12))]
        vals[0] = rng.randint(0, 9)
        root = build(vals)
        assert rob_tree(root) == brute_rob(root), vals


def test_rob_tree_large():
    rng = random.Random(7777)
    root = complete_tree(16, rng)  # 65,535 nodes: re-solving grandchildren without a memo explodes
    chain = None
    for v in range(400):  # a path: rob every other node
        chain = TreeNode(v, chain)
    with time_limit(1.5):
        got = rob_tree(root)
        assert rob_tree(chain) == sum(range(1, 400, 2))
    assert got > 0


def test_assignment_examples():
    assert min_assignment_cost([[9, 2, 7, 8], [6, 4, 3, 7], [5, 8, 1, 8], [7, 6, 9, 4]]) == 13  # 2+6+1+4
    assert min_assignment_cost([[5]]) == 5
    assert min_assignment_cost([]) == 0
    assert min_assignment_cost([[1, 2], [1, 100]]) == 3  # greedy (person 0 takes 1) gives 102


def test_assignment_random_against_brute():
    rng = random.Random(770)
    for _ in range(60):
        n = rng.randint(1, 6)
        cost = [[rng.randint(0, 20) for _ in range(n)] for _ in range(n)]
        assert min_assignment_cost(cost) == brute_assign(cost), cost


def test_assignment_n12_needs_bitmask_dp():
    rng = random.Random(7712)
    n = 12
    cost = [[rng.randint(10, 99) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        cost[i][(i * 5) % n] = 1  # a planted perfect assignment of cost 12
    with time_limit(1.5):  # 12! = 479,001,600 permutations is far too many
        assert min_assignment_cost(cost) == 12
        cost2 = [[(i * 7 + j * 13) % 50 + 1 for j in range(n)] for i in range(n)]
        got = min_assignment_cost(cost2)
    assert n <= got <= 50 * n
