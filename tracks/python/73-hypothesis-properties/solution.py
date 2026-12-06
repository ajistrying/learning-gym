from itertools import groupby

import pytest
from hypothesis import assume, example, given
from hypothesis import strategies as st

from impl import chunk, dedupe, rle_decode, rle_encode

# st.text() almost never produces "aaaaaaaaaaaa", so build strings out of runs to reach long ones.
runs = st.lists(st.tuples(st.characters(), st.integers(1, 30))).map(lambda rs: "".join(c * n for c, n in rs))
texts = st.text() | runs


@given(texts)
@example("")                     # pin the edge case so it runs every time, whatever the generator does
def test_rle_round_trip(s):
    assert rle_decode(rle_encode(s)) == s


@given(texts)
def test_rle_matches_groupby_oracle(s):
    # Oracle: a slower, obviously-correct implementation of the same thing.
    assert rle_encode(s) == [(ch, len(list(g))) for ch, g in groupby(s)]


@given(texts)
@example("")
def test_rle_invariants(s):
    pairs = rle_encode(s)
    assert all(n >= 1 for _, n in pairs)
    assert all(a[0] != b[0] for a, b in zip(pairs, pairs[1:]))
    assert sum(n for _, n in pairs) == len(s)


@given(st.lists(st.integers(0, 5)))  # a tiny value range means plenty of duplicates, adjacent or not
def test_dedupe_matches_dict_fromkeys_oracle(items):
    assert dedupe(items) == list(dict.fromkeys(items))


@given(st.lists(st.integers()))
def test_dedupe_is_idempotent_and_keeps_every_value(items):
    once = dedupe(items)
    assert dedupe(once) == once
    assert set(once) == set(items) and len(once) == len(set(items))


@given(st.lists(st.integers()), st.integers(1, 10))
@example([], 3)
def test_chunk_concatenates_back_and_respects_size(items, size):
    chunks = chunk(items, size)
    assert [x for c in chunks for x in c] == items
    assert all(1 <= len(c) <= size for c in chunks)
    assert all(len(c) == size for c in chunks[:-1])


@given(st.lists(st.integers(), min_size=1), st.integers(1, 10))
def test_last_chunk_holds_the_remainder(items, size):
    assume(len(items) % size)  # only inputs that don't divide evenly
    assert len(chunk(items, size)[-1]) == len(items) % size


@given(st.integers(max_value=0))
def test_chunk_rejects_sizes_below_one(size):
    with pytest.raises(ValueError, match="size"):
        chunk([1, 2, 3], size)
