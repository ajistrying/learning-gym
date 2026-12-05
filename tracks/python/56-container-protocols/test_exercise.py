from collections.abc import Sequence

import pytest

from exercise import Playlist

TRACKS = ["Bohemian Rhapsody", "Heroes", "Hallelujah", "Heroes", "Jolene"]


def make():
    return Playlist(TRACKS)


def test_len_and_truthiness():
    assert len(make()) == 5
    assert len(Playlist()) == 0
    assert not Playlist() and make()


def test_copies_its_input():
    source = list(TRACKS)
    p = Playlist(source)
    source.append("Toxic")
    assert len(p) == 5
    p2 = Playlist(t for t in TRACKS)  # any iterable, including a one-shot generator
    assert len(p2) == 5


def test_iterates_in_order_and_more_than_once():
    p = make()
    assert list(p) == TRACKS
    assert list(p) == TRACKS
    assert iter(p) is not p


def test_integer_indexing():
    p = make()
    assert p[0] == "Bohemian Rhapsody"
    assert p[-1] == "Jolene"
    with pytest.raises(IndexError):
        p[5]
    with pytest.raises(TypeError):
        p["Heroes"]


def test_slicing_returns_a_playlist():
    p = make()
    assert p[1:3] == Playlist(["Heroes", "Hallelujah"])
    assert isinstance(p[::2], Playlist) and list(p[::2]) == ["Bohemian Rhapsody", "Hallelujah", "Jolene"]
    assert p[10:] == Playlist()


def test_membership_ignores_case():
    p = make()
    assert "bohemian rhapsody" in p
    assert "JOLENE" in p
    assert "Toxic" not in p
    assert 42 not in p


def test_it_is_a_sequence_with_free_methods():
    p = make()
    assert isinstance(p, Sequence)
    assert p.index("Hallelujah") == 2
    assert p.count("Heroes") == 2
    assert list(reversed(p)) == TRACKS[::-1]


def test_append():
    p = Playlist(["Heroes"])
    p.append("Jolene")
    assert list(p) == ["Heroes", "Jolene"]


def test_equality_and_hashing():
    assert make() == Playlist(TRACKS)
    assert make() != Playlist(TRACKS[::-1])
    assert make() != TRACKS  # a list is not a playlist
    with pytest.raises(TypeError):
        hash(make())  # mutable containers are unhashable, like list


def test_concatenation():
    joined = Playlist(["Heroes"]) + Playlist(["Jolene"])
    assert joined == Playlist(["Heroes", "Jolene"])
    with pytest.raises(TypeError):
        Playlist(["Heroes"]) + ["Jolene"]


def test_repr():
    assert repr(Playlist(["Heroes", "Jolene"])) == "Playlist(['Heroes', 'Jolene'])"
