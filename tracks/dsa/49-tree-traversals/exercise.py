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


def preorder(root) -> list:
    """node, left, right. Recursive."""
    raise NotImplementedError


def inorder(root) -> list:
    """left, node, right. Recursive."""
    raise NotImplementedError


def postorder(root) -> list:
    """left, right, node. Recursive."""
    raise NotImplementedError


def preorder_iter(root) -> list:
    """Same output as preorder, with an explicit stack (no recursion)."""
    raise NotImplementedError


def inorder_iter(root) -> list:
    """Same output as inorder, with an explicit stack (no recursion)."""
    raise NotImplementedError


def postorder_iter(root) -> list:
    """Same output as postorder, with an explicit stack (no recursion)."""
    raise NotImplementedError
