import random

import pytest

from exercise import BST, Node


def build(*keys):
    t = BST()
    for k in keys:
        t.insert(k)
    return t


def check_invariant(node, lo=None, hi=None):
    if node is None:
        return
    assert (lo is None or node.key > lo) and (hi is None or node.key < hi), "BST invariant broken"
    check_invariant(node.left, lo, node.key)
    check_invariant(node.right, node.key, hi)


def test_empty():
    t = BST()
    assert len(t) == 0 and t.inorder() == [] and t.height() == 0 and 1 not in t
    with pytest.raises(ValueError):
        t.min()
    with pytest.raises(ValueError):
        t.max()
    assert t.delete(1) is False


def test_insert_shape_and_search():
    t = build(8, 3, 10, 1, 6, 14, 3)
    assert isinstance(t.root, Node) and t.root.key == 8
    assert t.root.left.key == 3 and t.root.right.right.key == 14
    assert len(t) == 6 and t.inorder() == [1, 3, 6, 8, 10, 14]
    assert 6 in t and 7 not in t
    assert (t.min(), t.max()) == (1, 14)
    assert t.height() == 3


def test_height_of_chain():
    assert build(1, 2, 3, 4, 5).height() == 5
    assert build(7).height() == 1


def test_delete_leaf_one_child_two_children_root():
    t = build(8, 3, 10, 1, 6, 14, 4, 7, 13)
    assert t.delete(1)            # leaf
    assert t.delete(14)           # one child (13)
    assert t.delete(3)            # two children: successor is 4
    assert t.delete(8)            # root with two children
    assert not t.delete(99)
    assert t.inorder() == [4, 6, 7, 10, 13] and len(t) == 5
    check_invariant(t.root)


def test_delete_down_to_empty():
    t = build(2, 1, 3)
    for k in (2, 1, 3):
        assert t.delete(k)
    assert t.root is None and len(t) == 0


def test_random_against_sorted_set():
    rng = random.Random(5)
    t, ref = BST(), set()
    for _ in range(3000):
        k = rng.randint(0, 300)
        if rng.random() < 0.6:
            t.insert(k)
            ref.add(k)
        else:
            assert t.delete(k) == (k in ref)
            ref.discard(k)
    assert t.inorder() == sorted(ref) and len(t) == len(ref)
    check_invariant(t.root)
