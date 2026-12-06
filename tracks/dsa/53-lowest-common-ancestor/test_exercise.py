import random
import sys

import pytest

from exercise import TreeNode, from_level_order, lca, lca_bst


@pytest.fixture
def deep_recursion():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    yield
    sys.setrecursionlimit(old)


@pytest.fixture
def default_recursion():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    yield
    sys.setrecursionlimit(old)


def find(root, val):
    stack = [root]
    while stack:
        n = stack.pop()
        if n is None:
            continue
        if n.val == val:
            return n
        stack += [n.left, n.right]
    raise KeyError(val)


def parents(root):
    par, stack = {id(root): None}, [root]
    while stack:
        n = stack.pop()
        for c in (n.left, n.right):
            if c:
                par[id(c)] = n
                stack.append(c)
    return par


def ref_lca(root, p, q):
    par = parents(root)
    seen, n = set(), p
    while n:
        seen.add(id(n))
        n = par[id(n)]
    n = q
    while id(n) not in seen:
        n = par[id(n)]
    return n


def random_tree(n, rng, value=lambda i: i):
    nodes = [TreeNode(value(0))]
    for i in range(1, n):
        while True:
            parent, side = rng.choice(nodes), rng.choice(("left", "right"))
            if getattr(parent, side) is None:
                setattr(parent, side, TreeNode(value(i)))
                nodes.append(getattr(parent, side))
                break
    return nodes[0], nodes


#            3
#         /     \
#        5       1
#       / \     / \
#      6   2   0   8
#         / \
#        7   4
TREE = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]

#            6
#         /     \
#        2       8
#       / \     / \
#      0   4   7   9
#         / \
#        3   5
BST = [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5]


class TestBinaryTree:
    @pytest.mark.parametrize("a,b,want", [(5, 1, 3), (5, 4, 5), (7, 4, 2), (6, 4, 5), (7, 8, 3), (0, 8, 1), (2, 2, 2)])
    def test_lesson_tree(self, a, b, want):
        root = from_level_order(TREE)
        assert lca(root, find(root, a), find(root, b)) is find(root, want)
        assert lca(root, find(root, b), find(root, a)) is find(root, want)

    def test_root_and_single(self):
        one = TreeNode(1)
        assert lca(one, one, one) is one
        root = from_level_order([1, 2])
        assert lca(root, root, root.left) is root

    def test_compares_nodes_not_values(self):
        #      1
        #     / \
        #    1   1
        #   /     \
        #  1       1
        root = from_level_order([1, 1, 1, 1, None, None, 1])
        a, b = root.left.left, root.right.right
        assert lca(root, a, root.left) is root.left
        assert lca(root, a, b) is root

    def test_random_against_parent_pointers(self):
        rng = random.Random(53)
        for _ in range(200):
            root, nodes = random_tree(rng.randint(1, 40), rng, value=lambda i: rng.randint(0, 3))
            p, q = rng.choice(nodes), rng.choice(nodes)
            assert lca(root, p, q) is ref_lca(root, p, q)

    def test_deep_line(self, deep_recursion):
        root = node = TreeNode(0)
        nodes = [root]
        for i in range(1, 10_000):
            node.right = TreeNode(i)
            node = node.right
            nodes.append(node)
        assert lca(root, nodes[5_000], nodes[-1]) is nodes[5_000]
        assert lca(root, nodes[-1], nodes[-2]) is nodes[-2]


class TestBST:
    @pytest.mark.parametrize("a,b,want", [(2, 8, 6), (2, 4, 2), (3, 5, 4), (0, 5, 2), (7, 9, 8), (3, 9, 6), (5, 5, 5)])
    def test_lesson_bst(self, a, b, want):
        root = from_level_order(BST)
        assert lca_bst(root, find(root, a), find(root, b)) is find(root, want)
        assert lca_bst(root, find(root, b), find(root, a)) is find(root, want)

    def test_random(self):
        rng = random.Random(1)
        for _ in range(200):
            root = None
            for v in rng.sample(range(1000), rng.randint(1, 50)):
                new = TreeNode(v)
                if root is None:
                    root = new
                    continue
                node = root
                while True:
                    side = "left" if v < node.val else "right"
                    if getattr(node, side) is None:
                        setattr(node, side, new)
                        break
                    node = getattr(node, side)
            nodes, stack = [], [root]
            while stack:
                n = stack.pop()
                nodes.append(n)
                stack += [c for c in (n.left, n.right) if c]
            p, q = rng.choice(nodes), rng.choice(nodes)
            assert lca_bst(root, p, q) is ref_lca(root, p, q)

    def test_deep_line_is_iterative(self, default_recursion):
        root = node = TreeNode(0)
        nodes = [root]
        for i in range(1, 10_000):  # sorted inserts: a 10,000-deep line
            node.right = TreeNode(i)
            node = node.right
            nodes.append(node)
        assert lca_bst(root, nodes[9_998], nodes[9_999]) is nodes[9_998]
        assert lca_bst(root, nodes[3], nodes[9_999]) is nodes[3]
