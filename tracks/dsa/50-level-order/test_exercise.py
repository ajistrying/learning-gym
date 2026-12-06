import random
import time

from exercise import TreeNode, from_level_order, level_order, right_side_view, zigzag

#         1
#       /   \
#      2     3
#     / \     \
#    4   5     6
#       /
#      7
LESSON = [1, 2, 3, 4, 5, None, 6, None, None, 7]


def ref_levels(root):
    levels = {}

    def walk(node, d):
        if node:
            levels.setdefault(d, []).append(node.val)
            walk(node.left, d + 1)
            walk(node.right, d + 1)

    walk(root, 0)
    return [levels[d] for d in sorted(levels)]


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


def test_empty_and_single():
    assert level_order(None) == [] and right_side_view(None) == [] and zigzag(None) == []
    one = TreeNode(9)
    assert level_order(one) == [[9]] and right_side_view(one) == [9] and zigzag(one) == [[9]]


def test_lesson_tree():
    root = from_level_order(LESSON)
    assert level_order(root) == [[1], [2, 3], [4, 5, 6], [7]]
    assert right_side_view(root) == [1, 3, 6, 7]
    assert zigzag(root) == [[1], [3, 2], [4, 5, 6], [7]]


def test_right_view_sees_a_left_node_when_right_is_shorter():
    root = from_level_order([1, 2, 3, 4])  # 4 hangs under 2, nothing on the right that deep
    assert right_side_view(root) == [1, 3, 4]
    assert zigzag(root) == [[1], [3, 2], [4]]


def test_duplicates_and_negatives():
    root = from_level_order([0, -1, -1, 5, None, None, 5])
    assert level_order(root) == [[0], [-1, -1], [5, 5]]
    assert right_side_view(root) == [0, -1, 5]


def test_random_trees_match_reference():
    rng = random.Random(50)
    for _ in range(200):
        root = random_tree(rng.randint(0, 50), rng)
        want = ref_levels(root)
        assert level_order(root) == want
        assert right_side_view(root) == [lvl[-1] for lvl in want]
        assert zigzag(root) == [lvl[::-1] if d % 2 else lvl for d, lvl in enumerate(want)]


def test_deep_line_and_wide_tree():
    n = 10_000
    root = node = TreeNode(0)
    for i in range(1, n):  # zigzag line, depth 10,000: BFS has no recursion to overflow
        child = TreeNode(i)
        setattr(node, "left" if i % 2 else "right", child)
        node = child
    start = time.perf_counter()
    assert level_order(root) == [[i] for i in range(n)]
    assert right_side_view(root) == list(range(n))
    wide = from_level_order(list(range(2**16 - 1)))  # perfect tree, last level has 32,768 nodes
    levels = level_order(wide)
    assert len(levels) == 16 and len(levels[-1]) == 2**15
    assert zigzag(wide)[15][0] == 2**16 - 2
    assert time.perf_counter() - start < 1.5, "should be O(n): use collections.deque, not list.pop(0)"
