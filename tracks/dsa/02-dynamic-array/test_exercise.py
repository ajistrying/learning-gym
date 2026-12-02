import pytest

from exercise import DynamicArray


def test_starts_empty():
    a = DynamicArray()
    assert len(a) == 0 and a.capacity == 1 and a.copies == 0
    assert list(a) == []


def test_append_index_and_set():
    a = DynamicArray()
    for x in "abcde":
        a.append(x)
    assert len(a) == 5 and list(a) == list("abcde")
    assert a[0] == "a" and a[4] == "e"
    a[2] = "C"
    assert list(a) == ["a", "b", "C", "d", "e"]


def test_out_of_range():
    a = DynamicArray()
    a.append(1)
    for bad in (1, -1, 10):
        with pytest.raises(IndexError):
            a[bad]
        with pytest.raises(IndexError):
            a[bad] = 0


def test_capacity_doubles_and_block_is_fixed_size():
    a = DynamicArray()
    seen = []
    for i in range(17):
        a.append(i)
        assert len(a._data) == a.capacity, "_data must be the whole block, sized to capacity"
        seen.append(a.capacity)
    assert sorted(set(seen)) == [1, 2, 4, 8, 16, 32]


def test_amortized_copies():
    a = DynamicArray()
    n = 100_000
    for i in range(n):
        a.append(i)
    assert a.copies < 2 * n, "doubling should keep total copies under 2n"
    assert a[n - 1] == n - 1


def test_pop():
    a = DynamicArray()
    with pytest.raises(IndexError):
        a.pop()
    for i in range(3):
        a.append(i)
    assert a.pop() == 2 and len(a) == 2
    with pytest.raises(IndexError):
        a[2]
    a.append(9)
    assert list(a) == [0, 1, 9]
