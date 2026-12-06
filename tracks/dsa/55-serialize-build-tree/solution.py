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


def serialize(root) -> str:
    out, stack = [], [root]
    while stack:  # preorder with "#" for every missing child
        node = stack.pop()
        if node is None:
            out.append("#")
            continue
        out.append(str(node.val))
        stack.append(node.right)
        stack.append(node.left)
    return ",".join(out)


def deserialize(data: str):
    tokens = iter(data.split(","))

    def build():  # consumes exactly the tokens of one subtree
        tok = next(tokens)
        if tok == "#":
            return None
        node = TreeNode(int(tok))
        node.left = build()
        node.right = build()
        return node

    return build()


def build_tree(preorder: list, inorder: list):
    where = {v: i for i, v in enumerate(inorder)}
    roots = iter(preorder)  # preorder hands out subtree roots in exactly the order build() needs them

    def build(lo, hi):  # the subtree whose values are inorder[lo:hi]
        if lo >= hi:
            return None
        node = TreeNode(next(roots))
        mid = where[node.val]
        node.left = build(lo, mid)
        node.right = build(mid + 1, hi)
        return node

    return build(0, len(inorder))
