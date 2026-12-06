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


def has_path_sum(root, target) -> bool:
    """Is there a root-to-LEAF path whose values add up to target? Empty tree: False."""
    raise NotImplementedError


def count_paths(root, k) -> int:
    """Number of downward paths (start at any node, go only to children, stop at any node, 1+ nodes)
    whose values add up to k. O(n)."""
    raise NotImplementedError


def max_path_sum(root) -> int:
    """Largest sum of any path (1+ nodes, any start and end, each node at most once). root is not None."""
    raise NotImplementedError
