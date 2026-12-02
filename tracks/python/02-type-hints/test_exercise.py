import pytest

from exercise import Stack, first, group_by, parse_int


def test_parse_int():
    assert parse_int(" 42 ") == 42
    assert parse_int("-7") == -7
    assert parse_int("4.2") is None
    assert parse_int("") is None


def test_first():
    assert first([3, 2, 1]) == 3
    assert first("abc") == "a"
    assert first([]) is None


def test_first_uses_pep695_generics():
    assert len(first.__type_params__) == 1


def test_group_by_keeps_order():
    words = ["apple", "bob", "avocado", "cat", "banana"]
    assert group_by(words, lambda w: w[0]) == {
        "a": ["apple", "avocado"], "b": ["bob", "banana"], "c": ["cat"]}
    assert group_by([], len) == {}
    assert len(group_by.__type_params__) == 2


def test_stack():
    s: Stack[int] = Stack()
    assert len(s) == 0 and s.peek() is None
    s.push(1)
    s.push(2)
    assert s.peek() == 2 and len(s) == 2
    assert s.pop() == 2 and s.pop() == 1
    with pytest.raises(IndexError):
        s.pop()
    assert len(Stack.__type_params__) == 1
