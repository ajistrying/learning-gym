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
    if head is None:
        return
    slow = fast = head
    while fast.next is not None and fast.next.next is not None:  # slow stops on the FIRST middle
        slow, fast = slow.next, fast.next.next
    second, slow.next = slow.next, None  # cut: first half keeps the extra node when length is odd
    prev = None
    while second is not None:
        nxt = second.next
        second.next = prev
        prev, second = second, nxt
    first, second = head, prev
    while second is not None:  # zip: first half, reversed second half, alternately
        n1, n2 = first.next, second.next
        first.next, second.next = second, n1
        first, second = n1, n2


def copy_random_list(head: RandomNode | None) -> RandomNode | None:
    if head is None:
        return None
    cur = head  # 1) weave: A -> A' -> B -> B' -> ...
    while cur is not None:
        cur.next = RandomNode(cur.val, cur.next)
        cur = cur.next.next
    cur = head  # 2) X'.random is the node right after X.random
    while cur is not None:
        if cur.random is not None:
            cur.next.random = cur.random.next
        cur = cur.next.next
    new_head, cur = head.next, head  # 3) unweave, restoring the original list
    while cur is not None:
        copy = cur.next
        cur.next = copy.next
        copy.next = copy.next.next if copy.next is not None else None
        cur = cur.next
    return new_head
