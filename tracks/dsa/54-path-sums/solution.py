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
from collections import Counter


def has_path_sum(root, target) -> bool:
    if root is None:
        return False
    rest = target - root.val
    if root.left is None and root.right is None:
        return rest == 0
    return has_path_sum(root.left, rest) or has_path_sum(root.right, rest)


def count_paths(root, k) -> int:
    seen = Counter({0: 1})  # prefix sums on the current root-to-node path (0 = the empty prefix)

    def walk(node, total):
        if node is None:
            return 0
        total += node.val
        found = seen[total - k]  # each earlier prefix equal to total - k starts a path ending here
        seen[total] += 1
        found += walk(node.left, total) + walk(node.right, total)
        seen[total] -= 1  # leaving this node: it is no longer on the path
        return found

    return walk(root, 0)


def max_path_sum(root) -> int:
    best = root.val

    def gain(node):  # best sum of a path that starts at node and goes down (possibly just node)
        nonlocal best
        if node is None:
            return 0
        left, right = max(gain(node.left), 0), max(gain(node.right), 0)  # a negative branch is dropped
        best = max(best, node.val + left + right)  # the path that bends here
        return node.val + max(left, right)  # a parent can extend only one branch

    gain(root)
    return best
