import inspect
import io
import random
import re
import sys
import time
import tokenize

import pytest

from exercise import TreeNode, build_tree, deserialize, from_level_order, serialize, to_level_order


@pytest.fixture
def deep_recursion():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(50_000)
    yield
    sys.setrecursionlimit(old)


def code_only(src):
    """src with comments and string literals blanked, so the ban scan ignores prose and docstrings."""
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    chars = list(src)
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type in (tokenize.COMMENT, tokenize.STRING, tokenize.FSTRING_MIDDLE):
            for i in range(starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]):
                if chars[i] != "\n":
                    chars[i] = " "
    return "".join(chars)


def shape(root):
    """Exact structure and values, as a tuple (iterative, so deep trees are fine)."""
    return tuple(to_level_order(root))


def random_tree(n, rng, values):
    if n == 0:
        return None
    vals = iter(values)
    nodes = [TreeNode(next(vals))]
    for _ in range(1, n):
        while True:
            parent, side = rng.choice(nodes), rng.choice(("left", "right"))
            if getattr(parent, side) is None:
                setattr(parent, side, TreeNode(next(vals)))
                nodes.append(getattr(parent, side))
                break
    return nodes[0]


def pre_in(root):
    pre, ino, stack, node = [], [], [], root
    walk = [root] if root else []
    while walk:
        n = walk.pop()
        pre.append(n.val)
        walk += [c for c in (n.right, n.left) if c]
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        ino.append(node.val)
        node = node.right
    return pre, ino


def chain(n, side):
    root = node = TreeNode(0)
    for i in range(1, n):
        setattr(node, side, TreeNode(i))
        node = getattr(node, side)
    return root


class TestSerialize:
    def test_no_shortcuts(self):
        for fn in (serialize, deserialize):
            src = code_only(inspect.getsource(fn))
            for banned in (r"\bfrom_level_order\b", r"\bto_level_order\b", r"\bpickle\b", r"\beval\(", r"\bexec\("):
                assert not re.search(banned, src), f"write the encoding yourself, not with {banned!r}"

    def test_empty_and_single(self):
        s = serialize(None)
        assert isinstance(s, str) and deserialize(s) is None
        assert shape(deserialize(serialize(TreeNode(7)))) == (7,)

    @pytest.mark.parametrize("values", [
        [1, 2, 3, None, None, 4, 5],
        [1, None, 2, 3],
        [1, 2, None, 3, None, 4],
        [-1, -22, 333, 0, None, None, -4444],
        [5, 5, 5, None, 5],
    ])
    def test_round_trip(self, values):
        root = from_level_order(values)
        data = serialize(root)
        assert isinstance(data, str)
        assert to_level_order(deserialize(data)) == values

    def test_shapes_with_same_values_differ(self):
        left, right = from_level_order([1, 2]), from_level_order([1, None, 2])
        assert serialize(left) != serialize(right)
        assert shape(deserialize(serialize(left))) == (1, 2)
        assert shape(deserialize(serialize(right))) == (1, None, 2)

    def test_random_round_trips(self):
        rng = random.Random(55)
        for _ in range(200):
            n = rng.randint(0, 40)
            root = random_tree(n, rng, [rng.randint(-1000, 1000) for _ in range(n)])
            assert shape(deserialize(serialize(root))) == shape(root)

    def test_deep_and_wide(self, deep_recursion):
        start = time.perf_counter()
        for root in (chain(10_000, "left"), chain(10_000, "right"), from_level_order(list(range(2**15 - 1)))):
            assert shape(deserialize(serialize(root))) == shape(root)
        assert time.perf_counter() - start < 1.5


class TestBuildTree:
    def test_lesson_example(self):
        #      3
        #     / \
        #    9   20
        #       /  \
        #      15   7
        root = build_tree([3, 9, 20, 15, 7], [9, 3, 15, 20, 7])
        assert to_level_order(root) == [3, 9, 20, None, None, 15, 7]

    def test_small(self):
        assert build_tree([], []) is None
        assert to_level_order(build_tree([1], [1])) == [1]
        assert to_level_order(build_tree([1, 2], [2, 1])) == [1, 2]
        assert to_level_order(build_tree([1, 2], [1, 2])) == [1, None, 2]

    def test_does_not_mutate_inputs(self):
        pre, ino = [3, 9, 20, 15, 7], [9, 3, 15, 20, 7]
        build_tree(pre, ino)
        assert pre == [3, 9, 20, 15, 7] and ino == [9, 3, 15, 20, 7]

    def test_random(self):
        rng = random.Random(5)
        for _ in range(300):
            n = rng.randint(1, 40)
            root = random_tree(n, rng, rng.sample(range(-100, 100), n))
            assert shape(build_tree(*pre_in(root))) == shape(root)

    def test_deep_lines_are_linear(self, deep_recursion):
        """Slicing lists and calling inorder.index at every node is O(n^2): seconds on these."""
        n = 20_000
        start = time.perf_counter()
        right = build_tree(list(range(n)), list(range(n)))
        left = build_tree(list(range(n)), list(range(n))[::-1])
        assert time.perf_counter() - start < 1.0, "should be O(n): map value -> inorder index, no slicing"
        assert shape(right) == shape(chain(n, "right"))
        assert shape(left) == shape(chain(n, "left"))
