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


def reverse_between(head: ListNode | None, left: int, right: int) -> ListNode | None:
    dummy = ListNode(None, head)  # so "the node before position left" always exists
    before = dummy
    for _ in range(left - 1):
        before = before.next
    first = before.next  # becomes the last node of the reversed segment
    prev, cur = None, first
    for _ in range(right - left + 1):
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    before.next = prev  # new segment head
    first.next = cur  # reconnect to the rest
    return dummy.next


def reverse_k_group(head: ListNode | None, k: int) -> ListNode | None:
    dummy = ListNode(None, head)
    group_prev = dummy
    while True:
        kth = group_prev
        for _ in range(k):
            kth = kth.next
            if kth is None:
                return dummy.next  # fewer than k left: keep them as they are
        group_next = kth.next
        prev, cur = group_next, group_prev.next  # reversed group's tail will point at group_next
        while cur is not group_next:
            nxt = cur.next
            cur.next = prev
            prev, cur = cur, nxt
        first = group_prev.next
        group_prev.next = kth
        group_prev = first
