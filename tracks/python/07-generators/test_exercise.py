import inspect
from itertools import count, islice

import pytest

from exercise import chunked, clean_lines, parse_records, running_total


@pytest.mark.parametrize("fn", [clean_lines, parse_records, running_total, chunked])
def test_are_generator_functions(fn):
    assert inspect.isgeneratorfunction(fn)


def test_clean_lines():
    assert list(clean_lines(["  a ", "", "# c", "b\n", "   "])) == ["a", "b"]


def test_parse_records():
    assert list(parse_records(["ann,5", "bob,-2"])) == [("ann", 5), ("bob", -2)]


def test_pipeline():
    raw = ["# export", "ann,10", "", "bob,5", "ann,-3"]
    totals = running_total(amount for _, amount in parse_records(clean_lines(raw)))
    assert list(totals) == [10, 15, 12]


def test_works_on_infinite_input():
    endless = (f"user{i},{i}" for i in count())
    assert list(islice(running_total(a for _, a in parse_records(clean_lines(endless))), 4)) == [0, 1, 3, 6]
    assert next(chunked(count(), 3)) == [0, 1, 2]


def test_chunked():
    assert list(chunked("abcdefg", 3)) == [["a", "b", "c"], ["d", "e", "f"], ["g"]]
    assert list(chunked([], 2)) == []
    with pytest.raises(ValueError):
        list(chunked([1], 0))


def test_single_use():
    g = clean_lines(["a"])
    assert list(g) == ["a"] and list(g) == []
