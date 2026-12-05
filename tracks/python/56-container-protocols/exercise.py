"""Container protocols: a custom collection that behaves like a built-in.

See lesson.md for the exact behaviour the tests check.
"""

from collections.abc import Iterable


class Playlist:
    def __init__(self, tracks: Iterable[str] = ()) -> None:
        raise NotImplementedError

    # TODO: append, __len__, __getitem__ (ints and slices), __contains__ (case-insensitive),
    #       __iter__, __eq__, __add__, __repr__; and make it a collections.abc.Sequence
