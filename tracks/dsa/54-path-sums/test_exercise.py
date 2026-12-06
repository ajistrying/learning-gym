import random
import sys
import time

import pytest

from exercise import TreeNode, count_paths, from_level_order, has_path_sum, max_path_sum


@pytest.fixture
def deep_recursion():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    yield
    sys.setrecursionlimit(old)


def random_tree(n, rng, lo, hi):
    nodes = [TreeNode(rng.randint(lo, hi))]
    for _ in range(1, n):
        while True:
            parent, side = rng.choice(nodes), rng.choice(("left", "right"))
            if getattr(parent, side) is None:
                setattr(parent, side, TreeNode(rng.randint(lo, hi)))
                nodes.append(getattr(parent, side))
                break
    return nodes[0]


def all_nodes(root):
    out, stack = [], [root] if root else []
    while stack:
        n = stack.pop()
        out.append(n)
        stack += [c for c in (n.left, n.right) if c]
    return out


def brute_count(root, k):
    def from_here(node, total):
        if node is None:
            return 0
        total += node.val
        return (total == k) + from_here(node.left, total) + from_here(node.right, total)
    return sum(from_here(n, 0) for n in all_nodes(root))


def brute_max(root):
    adj = {}
    for n in all_nodes(root):
        for c in (n.left, n.right):
            if c:
                adj.setdefault(id(n), []).append(c)
                adj.setdefault(id(c), []).append(n)
    best = root.val

    def dfs(node, prev, total):
        nonlocal best
        best = max(best, total)
        for nxt in adj.get(id(node), []):
            if nxt is not prev:
                dfs(nxt, node, total + nxt.val)

    for n in all_nodes(root):
        dfs(n, None, n.val)
    return best


def chain(values):
    root = node = TreeNode(values[0])
    for i, v in enumerate(values[1:]):
        child = TreeNode(v)
        setattr(node, "left" if i % 2 else "right", child)
        node = child
    return root


#            5
#          /   \
#         4     8
#        /     / \
#      11    13   4
#     /  \          \
#    7    2          1
LESSON = [5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]


class TestHasPathSum:
    def test_lesson_tree(self):
        root = from_level_order(LESSON)
        for target in (27, 22, 26, 18):  # 5-4-11-7, 5-4-11-2, 5-8-13, 5-8-4-1
            assert has_path_sum(root, target), target
        for target in (9, 20, 5, 0, 17):  # 9 = 5+4 stops at a non-leaf
            assert not has_path_sum(root, target), target

    def test_must_end_at_a_leaf(self):
        assert not has_path_sum(from_level_order([1, 2]), 1)
        assert has_path_sum(from_level_order([1, 2]), 3)
        assert not has_path_sum(None, 0)
        assert has_path_sum(TreeNode(-3), -3)

    def test_negatives(self):
        root = from_level_order([-2, None, -3])
        assert has_path_sum(root, -5) and not has_path_sum(root, -2)


class TestCountPaths:
    def test_lesson_tree(self):
        #        10
        #       /  \
        #      5    -3
        #     / \     \
        #    3   2     11
        #   / \   \
        #  3  -2   1
        root = from_level_order([10, 5, -3, 3, 2, None, 11, 3, -2, None, 1])
        assert count_paths(root, 8) == 3  # 5-3, 5-2-1, -3-11
        assert count_paths(root, 18) == 3  # 10-5-3, 10-5-2-1, 10-(-3)-11
        assert count_paths(root, 3) == 3  # 3, 3, 2-1

    def test_small(self):
        assert count_paths(None, 0) == 0
        assert count_paths(TreeNode(5), 5) == 1
        assert count_paths(TreeNode(5), 0) == 0
        assert count_paths(from_level_order([1, -1, None, 1]), 0) == 2  # 1,-1 and -1,1
        assert count_paths(from_level_order([1, 2, 2]), 3) == 2  # siblings are not one downward path

    def test_random_against_brute_force(self):
        rng = random.Random(54)
        for _ in range(300):
            root = random_tree(rng.randint(1, 30), rng, -3, 3)
            k = rng.randint(-4, 4)
            assert count_paths(root, k) == brute_count(root, k)

    def test_deep_line_of_zeros(self, deep_recursion):
        n = 10_000
        start = time.perf_counter()
        assert count_paths(chain([0] * n), 0) == n * (n + 1) // 2
        assert count_paths(chain([1] * n), 3) == n - 2
        assert time.perf_counter() - start < 1.0, "must be O(n): prefix sums on the recursion path"


class TestMaxPathSum:
    @pytest.mark.parametrize("values,want", [
        ([1, 2, 3], 6),
        ([-10, 9, 20, None, None, 15, 7], 42),  # 15-20-7, skipping the root
        ([-3], -3),
        ([-2, -1], -1),  # all negative: the best single node
        ([2, -1], 2),
        ([1, -2, 3], 4),
        ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], 48),  # 7-11-4-5-8-13
        ([10, 2, 10, 20, 1, None, -25, None, None, None, None, 3, 4], 42),  # 20-2-10-10
    ])
    def test_examples(self, values, want):
        assert max_path_sum(from_level_order(values)) == want

    def test_random_against_brute_force(self):
        rng = random.Random(4)
        for _ in range(300):
            root = random_tree(rng.randint(1, 12), rng, -10, 10)
            assert max_path_sum(root) == brute_max(root)

    def test_deep_line(self, deep_recursion):
        n = 10_000
        start = time.perf_counter()
        assert max_path_sum(chain([1] * n)) == n
        assert max_path_sum(chain([-1] * n)) == -1
        assert max_path_sum(chain([-5] + [2] * (n - 1))) == 2 * (n - 1)
        assert time.perf_counter() - start < 1.0
