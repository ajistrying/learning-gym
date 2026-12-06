from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({self.val!r})"


def from_level_order(values):
    """[1, None, 2, 3] -> tree. LeetCode style: None marks a missing child, gaps have no children."""
    if not values or values[0] is None:
        return None
    it = iter(values)
    root = TreeNode(next(it))
    queue = deque([root])
    while queue:
        node = queue.popleft()
        left, right = next(it, None), next(it, None)
        if left is not None:
            node.left = TreeNode(left)
            queue.append(node.left)
        if right is not None:
            node.right = TreeNode(right)
            queue.append(node.right)
    return root


def to_level_order(root):
    """Inverse of from_level_order (trailing Nones trimmed)."""
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


# ---- your code below ----


def tree_facts(root) -> tuple[int, int, bool]:
    def facts(node):  # -> (height, best diameter inside this subtree, balanced)
        if node is None:
            return 0, 0, True
        lh, ld, lb = facts(node.left)
        rh, rd, rb = facts(node.right)
        return 1 + max(lh, rh), max(ld, rd, lh + rh), lb and rb and abs(lh - rh) <= 1

    return facts(root)


def max_depth(root) -> int:
    return tree_facts(root)[0]


def diameter(root) -> int:
    return tree_facts(root)[1]


def is_balanced(root) -> bool:
    return tree_facts(root)[2]
