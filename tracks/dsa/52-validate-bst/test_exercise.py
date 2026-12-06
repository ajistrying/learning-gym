import random
import sys

import pytest

from exercise import TreeNode, from_level_order, is_valid_bst, kth_smallest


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


class CountingNode(TreeNode):
    reads = 0

    @property
    def right(self):
        CountingNode.reads += 1
        return self._right

    @right.setter
    def right(self, node):
        self._right = node


def balanced_bst(lo, hi, cls=TreeNode):
    """Perfectly shaped BST holding lo..hi-1."""
    if lo >= hi:
        return None
    mid = (lo + hi) // 2
    return cls(mid, balanced_bst(lo, mid, cls), balanced_bst(mid + 1, hi, cls))


def insert(root, val):
    if root is None:
        return TreeNode(val)
    node = root
    while True:
        side = "left" if val < node.val else "right"
        if getattr(node, side) is None:
            setattr(node, side, TreeNode(val))
            return root
        node = getattr(node, side)


def nodes_of(root):
    out, stack = [], [root] if root else []
    while stack:
        n = stack.pop()
        out.append(n)
        stack += [c for c in (n.left, n.right) if c]
    return out


def ref_valid(root):
    vals, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        vals.append(node.val)
        node = node.right
    return all(a < b for a, b in zip(vals, vals[1:]))


def chain(values, side):
    root = node = TreeNode(values[0])
    for v in values[1:]:
        setattr(node, side, TreeNode(v))
        node = getattr(node, side)
    return root


class TestValidate:
    def test_small_cases(self):
        assert is_valid_bst(None)
        assert is_valid_bst(TreeNode(1))
        assert is_valid_bst(from_level_order([2, 1, 3]))
        assert not is_valid_bst(from_level_order([2, 3, 1]))
        assert is_valid_bst(from_level_order([8, 3, 10, 1, 6, None, 14, None, None, 4, 7, 13]))

    def test_grandchild_breaks_an_ancestor_bound(self):
        #      5
        #     / \
        #    1   6       3 < 6 is fine locally, but 3 sits in 5's right subtree
        #       / \
        #      3   7
        assert not is_valid_bst(from_level_order([5, 1, 6, None, None, 3, 7]))
        #      5
        #     /
        #    2           8 > 2 locally, but it is in 5's left subtree
        #     \
        #      8
        assert not is_valid_bst(from_level_order([5, 2, None, None, 8]))

    def test_duplicates_are_invalid(self):
        assert not is_valid_bst(from_level_order([2, 2, 3]))
        assert not is_valid_bst(from_level_order([2, 1, 2]))
        assert not is_valid_bst(from_level_order([5, 1, 6, None, None, 5]))  # equals an ancestor bound

    def test_extreme_values_need_no_sentinels(self):
        big = 2**63
        assert is_valid_bst(from_level_order([0, -big, big]))
        assert is_valid_bst(from_level_order([-(2**31)]))
        assert not is_valid_bst(from_level_order([-(2**31), -(2**31)]))
        assert is_valid_bst(from_level_order([0.5, -1e300, 1e300]))

    def test_random_against_inorder_reference(self):
        rng = random.Random(52)
        for _ in range(300):
            root = None
            for v in rng.sample(range(100), rng.randint(1, 30)):
                root = insert(root, v)
            assert is_valid_bst(root)
            if rng.random() < 0.8:  # corrupt one node
                rng.choice(nodes_of(root)).val = rng.randint(-5, 105)
            assert is_valid_bst(root) == ref_valid(root)

    def test_deep_lines(self, deep_recursion):
        n = 10_000
        assert is_valid_bst(chain(list(range(n)), "right"))
        assert is_valid_bst(chain(list(range(n, 0, -1)), "left"))
        bad = list(range(n))
        bad[-1] = 5  # last node breaks a bound set 9,990 levels up
        assert not is_valid_bst(chain(bad, "right"))


class TestKthSmallest:
    def test_small(self):
        root = from_level_order([5, 3, 6, 2, 4, None, None, 1])
        assert [kth_smallest(root, k) for k in range(1, 7)] == [1, 2, 3, 4, 5, 6]
        assert kth_smallest(TreeNode(42), 1) == 42

    def test_bad_k(self):
        root = from_level_order([2, 1, 3])
        for k in (0, -1, 4):
            with pytest.raises(ValueError):
                kth_smallest(root, k)
        with pytest.raises(ValueError):
            kth_smallest(None, 1)

    def test_random(self):
        rng = random.Random(7)
        for _ in range(100):
            vals = rng.sample(range(-500, 500), rng.randint(1, 40))
            root = None
            for v in vals:
                root = insert(root, v)
            k = rng.randint(1, len(vals))
            assert kth_smallest(root, k) == sorted(vals)[k - 1]

    def test_stops_early(self):
        root = balanced_bst(0, 1023, CountingNode)
        CountingNode.reads = 0
        assert kth_smallest(root, 3) == 2
        assert CountingNode.reads < 50, "you walked the whole tree; stop once you have popped k nodes"

    def test_deep_line_is_iterative(self, default_recursion):
        n = 10_000
        root = chain(list(range(n, 0, -1)), "left")  # sorted inserts in reverse: a 10,000-deep line
        assert kth_smallest(root, 1) == 1
        assert kth_smallest(root, n) == n
        assert kth_smallest(chain(list(range(n)), "right"), 9_999) == 9_998
