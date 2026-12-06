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




def merge_two_sorted(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = tail = ListNode(None)
    while a is not None and b is not None:
        if b.val < a.val:  # strict: on ties take from a first, so the merge is stable
            tail.next, b = b, b.next
        else:
            tail.next, a = a, a.next
        tail = tail.next
    tail.next = a if a is not None else b  # splice the leftover run in one step
    return dummy.next


def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    dummy = ListNode(None, head)
    lead = trail = dummy
    for _ in range(n):  # open a gap of n nodes
        lead = lead.next
    while lead.next is not None:  # when lead is on the last node, trail is just before the target
        lead, trail = lead.next, trail.next
    trail.next = trail.next.next
    return dummy.next
