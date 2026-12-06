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
    out = []

    def walk(node):
        if node:
            out.append(node.val)
            walk(node.left)
            walk(node.right)

    walk(root)
    return out


def inorder(root) -> list:
    out = []

    def walk(node):
        if node:
            walk(node.left)
            out.append(node.val)
            walk(node.right)

    walk(root)
    return out


def postorder(root) -> list:
    out = []

    def walk(node):
        if node:
            walk(node.left)
            walk(node.right)
            out.append(node.val)

    walk(root)
    return out


def preorder_iter(root) -> list:
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.right:  # pushed first so the left child is popped first
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return out


def inorder_iter(root) -> list:
    out, stack, node = [], [], root
    while stack or node:
        while node:  # walk all the way left, remembering the path
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.val)
        node = node.right
    return out


def postorder_iter(root) -> list:
    # node, right, left is a mirrored preorder; reversed it is left, right, node
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.left:
            stack.append(node.left)
        if node.right:
            stack.append(node.right)
    out.reverse()
    return out
