class ListNode:
    __slots__ = ("val", "next")  # no spare attribute for "visited" flags: pointers only

    def __init__(self, val, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return f"ListNode({self.val!r})"


def from_list(values, pos=-1):
    """Build a linked list. If pos >= 0, the tail's next points back at node `pos` (a cycle)."""
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


def to_list(head, limit=10**7):
    """Values from head to the end (acyclic lists only; `limit` guards against looping forever)."""
    out = []
    while head is not None and len(out) < limit:
        out.append(head.val)
        head = head.next
    return out


def has_cycle(head: ListNode | None) -> bool:
    raise NotImplementedError


def cycle_start(head: ListNode | None) -> ListNode | None:
    raise NotImplementedError


def middle_node(head: ListNode | None) -> ListNode | None:
    raise NotImplementedError
