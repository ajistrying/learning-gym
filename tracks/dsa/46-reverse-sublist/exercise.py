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
    raise NotImplementedError


def reverse_k_group(head: ListNode | None, k: int) -> ListNode | None:
    raise NotImplementedError
