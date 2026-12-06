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


def is_valid_bst(root) -> bool:
    """Every value in a node's left subtree is < its value, every value in its right subtree is >.
    Duplicates make it invalid. An empty tree is valid."""
    raise NotImplementedError


def kth_smallest(root, k: int):
    """k-th smallest value (1-based) of a valid BST. Raise ValueError if k < 1 or k > number of nodes.
    Iterative, and stop as soon as you have it."""
    raise NotImplementedError
