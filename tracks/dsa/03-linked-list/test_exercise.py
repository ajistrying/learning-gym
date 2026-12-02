import pytest

from exercise import LinkedList, Node


def build(*xs):
    ll = LinkedList()
    for x in xs:
        ll.push_back(x)
    return ll


def test_empty():
    ll = LinkedList()
    assert len(ll) == 0 and list(ll) == [] and ll.head is None and ll.tail is None
    with pytest.raises(IndexError):
        ll.pop_front()


def test_push_both_ends():
    ll = build(1, 2, 3)
    ll.push_front(0)
    assert list(ll) == [0, 1, 2, 3] and len(ll) == 4
    assert ll.head.value == 0 and ll.tail.value == 3 and ll.tail.next is None


def test_uses_nodes_not_lists():
    ll = build(1, 2)
    assert isinstance(ll.head, Node)
    assert not any(isinstance(v, (list, tuple, dict)) for v in vars(ll).values())


def test_pop_front_until_empty():
    ll = build("a", "b")
    assert ll.pop_front() == "a" and ll.pop_front() == "b"
    assert ll.head is None and ll.tail is None and len(ll) == 0
    ll.push_back("c")
    assert list(ll) == ["c"] and ll.head is ll.tail


def test_contains():
    ll = build(4, 5)
    assert 5 in ll and 6 not in ll


def test_remove_head_middle_tail_missing():
    ll = build(1, 2, 3, 2)
    assert ll.remove(2) and list(ll) == [1, 3, 2]
    assert ll.remove(1) and list(ll) == [3, 2]
    assert ll.remove(2) and list(ll) == [3] and ll.tail.value == 3
    assert not ll.remove(42)
    assert ll.remove(3) and ll.head is None and ll.tail is None and len(ll) == 0
    ll.push_back(7)
    assert list(ll) == [7]


def test_remove_tail_then_push_back():
    ll = build(1, 2)
    ll.remove(2)
    ll.push_back(3)
    assert list(ll) == [1, 3]


def test_reverse():
    ll = build(1, 2, 3, 4)
    first = ll.head
    ll.reverse()
    assert list(ll) == [4, 3, 2, 1]
    assert ll.tail is first and ll.tail.next is None
    ll.push_back(0)
    assert list(ll) == [4, 3, 2, 1, 0]
    empty = LinkedList()
    empty.reverse()
    assert list(empty) == []
    one = build(9)
    one.reverse()
    assert list(one) == [9] and one.head is one.tail
