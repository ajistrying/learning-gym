import random
import sys
import time

import pytest

from exercise import TreeNode, diameter, from_level_order, is_balanced, max_depth, tree_facts


@pytest.fixture
def deep_recursion():
    """A 10,000-node line needs 10,000 frames. Raise the limit for these tests only (see the lesson)."""
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    yield
    sys.setrecursionlimit(old)


class CountingNode(TreeNode):
    """Counts every read of .left/.right, to check you walk the tree once."""
    reads = 0

    @property
    def left(self):
        CountingNode.reads += 1
        return self._left

    @left.setter
    def left(self, node):
        self._left = node

    @property
    def right(self):
        CountingNode.reads += 1
        return self._right

    @right.setter
    def right(self, node):
        self._right = node


def counting_copy(values):
    """Same shape as from_level_order(values), built from CountingNodes."""
    src = from_level_order(values)
    stack, copy = [(src, None, None)], None
    while stack:
        node, parent, side = stack.pop()
        new = CountingNode(node.val)
        if parent is None:
            copy = new
        else:
            setattr(parent, side, new)
        for s in ("left", "right"):
            child = getattr(node, s)
            if child:
                stack.append((child, new, s))
    CountingNode.reads = 0
    return copy


def ref_height(node):
    return 0 if node is None else 1 + max(ref_height(node.left), ref_height(node.right))


def ref_facts(node):
    """Deliberately slow (height recomputed everywhere) but obviously right."""
    if node is None:
        return 0, 0, True
    l, r = ref_facts(node.left), ref_facts(node.right)
    lh, rh = ref_height(node.left), ref_height(node.right)
    return 1 + max(lh, rh), max(l[1], r[1], lh + rh), l[2] and r[2] and abs(lh - rh) <= 1


def random_tree(n, rng):
    if n == 0:
        return None
    nodes = [TreeNode(0)]
    for v in range(1, n):
        while True:
            parent, side = rng.choice(nodes), rng.choice(("left", "right"))
            if getattr(parent, side) is None:
                setattr(parent, side, TreeNode(v))
                nodes.append(getattr(parent, side))
                break
    return nodes[0]


def chain(n, side="left"):
    root = node = TreeNode(0)
    for i in range(1, n):
        setattr(node, side, TreeNode(i))
        node = getattr(node, side)
    return root


def test_empty_and_single():
    assert (max_depth(None), diameter(None), is_balanced(None)) == (0, 0, True)
    assert tree_facts(None) == (0, 0, True)
    assert tree_facts(TreeNode(1)) == (1, 0, True)


def test_lesson_tree():
    #        1
    #      /   \
    #     2     3
    #    / \
    #   4   5
    root = from_level_order([1, 2, 3, 4, 5])
    assert max_depth(root) == 3
    assert diameter(root) == 3  # 4-2-1-3 (or 5-2-1-3)
    assert is_balanced(root)
    assert tree_facts(root) == (3, 3, True)


def test_diameter_that_skips_the_root():
    #        1
    #       /
    #      2
    #     / \
    #    3   4
    #   /     \
    #  5       6
    #  the longest path 5-3-2-4-6 never touches 1
    root = from_level_order([1, 2, None, 3, 4, 5, None, None, 6])
    assert diameter(root) == 4
    assert max_depth(root) == 4
    assert not is_balanced(root)


def test_balanced_at_root_but_not_below():
    #         1
    #       /   \
    #      2     3
    #     /       \
    #    4         5
    #   /           \
    #  6             7
    root = from_level_order([1, 2, 3, 4, None, None, 5, 6, None, None, 7])
    assert not is_balanced(root), "root heights are equal (3 and 3) but node 2 has 2 vs 0"
    assert tree_facts(root) == (4, 6, False)


def test_random_trees_match_reference():
    rng = random.Random(51)
    for _ in range(300):
        root = random_tree(rng.randint(0, 25), rng)
        want = ref_facts(root)
        assert tree_facts(root) == want
        assert (max_depth(root), diameter(root), is_balanced(root)) == want


@pytest.mark.parametrize("fn", [max_depth, diameter, is_balanced, tree_facts], ids=lambda f: f.__name__)
def test_one_pass(fn):
    """Each node's children may be read a couple of times, not once per ancestor."""
    values = list(range(2**10 - 1))  # perfect tree of 1023 nodes
    root = counting_copy(values)
    fn(root)
    assert CountingNode.reads <= 4 * len(values), (
        f"{CountingNode.reads} child reads for {len(values)} nodes: are you recomputing heights at every node?")


def test_deep_line(deep_recursion):
    n = 10_000
    start = time.perf_counter()
    assert tree_facts(chain(n)) == (n, n - 1, False)
    assert max_depth(chain(n, "right")) == n
    assert diameter(chain(n, "right")) == n - 1
    assert is_balanced(chain(2)) and not is_balanced(chain(3))
    assert time.perf_counter() - start < 1.0, "should be O(n)"
