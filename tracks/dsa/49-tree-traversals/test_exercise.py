import random
import sys
import time

import pytest

from exercise import (TreeNode, from_level_order, inorder, inorder_iter, postorder, postorder_iter,
                      preorder, preorder_iter, to_level_order)

#         1
#       /   \
#      2     3
#     / \     \
#    4   5     6
LESSON = [1, 2, 3, 4, 5, None, 6]


def ref(node, order):
    if node is None:
        return []
    l, r = ref(node.left, order), ref(node.right, order)
    return {"pre": [node.val] + l + r, "in": l + [node.val] + r, "post": l + r + [node.val]}[order]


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


def chain(n, sides):
    root = node = TreeNode(0)
    for i in range(1, n):
        child = TreeNode(i)
        setattr(node, sides[i % len(sides)], child)
        node = child
    return root


def test_helpers_round_trip():
    assert to_level_order(from_level_order(LESSON)) == LESSON
    assert from_level_order([]) is None and to_level_order(None) == []


def test_empty_and_single():
    for f in (preorder, inorder, postorder, preorder_iter, inorder_iter, postorder_iter):
        assert f(None) == [], f.__name__
        assert f(TreeNode(7)) == [7], f.__name__


def test_lesson_tree_recursive():
    root = from_level_order(LESSON)
    assert preorder(root) == [1, 2, 4, 5, 3, 6]
    assert inorder(root) == [4, 2, 5, 1, 3, 6]
    assert postorder(root) == [4, 5, 2, 6, 3, 1]


def test_lesson_tree_iterative():
    root = from_level_order(LESSON)
    assert preorder_iter(root) == [1, 2, 4, 5, 3, 6]
    assert inorder_iter(root) == [4, 2, 5, 1, 3, 6]
    assert postorder_iter(root) == [4, 5, 2, 6, 3, 1]


def test_lopsided_shapes():
    root = from_level_order([1, None, 2, 3])  # 1 -> right 2 -> left 3
    assert preorder(root) == preorder_iter(root) == [1, 2, 3]
    assert inorder(root) == inorder_iter(root) == [1, 3, 2]
    assert postorder(root) == postorder_iter(root) == [3, 2, 1]


def test_does_not_mutate_tree():
    root = from_level_order(LESSON)
    for f in (preorder_iter, inorder_iter, postorder_iter, preorder, inorder, postorder):
        f(root)
    assert to_level_order(root) == LESSON


def test_random_trees_match_reference():
    rng = random.Random(49)
    for _ in range(200):
        root = random_tree(rng.randint(0, 40), rng)
        for order, rec, it in (("pre", preorder, preorder_iter), ("in", inorder, inorder_iter),
                               ("post", postorder, postorder_iter)):
            want = ref(root, order)
            assert rec(root) == want and it(root) == want, order


@pytest.mark.parametrize("sides", [("left",), ("right",), ("left", "right")], ids=["left-line", "right-line", "zigzag"])
def test_iterative_survives_deep_trees(sides):
    """10,000 nodes in a line: recursion would hit Python's ~1000-frame limit. The explicit stack doesn't care."""
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    try:
        n = 10_000
        root = chain(n, sides)
        start = time.perf_counter()
        pre, ino, post = preorder_iter(root), inorder_iter(root), postorder_iter(root)
        assert time.perf_counter() - start < 1.0, "should be O(n)"
    finally:
        sys.setrecursionlimit(old)
    assert pre == list(range(n))
    assert post == list(range(n))[::-1]
    assert sorted(ino) == list(range(n)) and len(ino) == n
    if sides == ("left",):
        assert ino == list(range(n))[::-1]
    if sides == ("right",):
        assert ino == list(range(n))
