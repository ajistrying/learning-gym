class ListNode:
    __slots__ = ("val", "next")

    def __init__(self, val, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return f"ListNode({self.val!r})"


def from_list(values):
    head = None
    for v in reversed(list(values)):
        head = ListNode(v, head)
    return head


def to_list(head):
    out = []
    while head is not None:
        out.append(head.val)
        head = head.next
    return out




class RandomNode:
    __slots__ = ("val", "next", "random")

    def __init__(self, val, next=None, random=None):
        self.val = val
        self.next = next
        self.random = random

    def __repr__(self):
        return f"RandomNode({self.val!r})"


def from_pairs(pairs):
    """[(val, random_index or None), ...] -> head of a RandomNode list."""
    nodes = [RandomNode(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        nodes[i].random = None if r is None else nodes[r]
    return nodes[0] if nodes else None


def to_pairs(head):
    """Inverse of from_pairs: [(val, index of random or None), ...]."""
    nodes = []
    while head is not None:
        nodes.append(head)
        head = head.next
    index = {id(n): i for i, n in enumerate(nodes)}
    return [(n.val, None if n.random is None else index[id(n.random)]) for n in nodes]


def reorder_list(head: ListNode | None) -> None:
    raise NotImplementedError


def copy_random_list(head: RandomNode | None) -> RandomNode | None:
    raise NotImplementedError
