"""Container protocols: a custom collection that behaves like a built-in."""

from collections.abc import Iterable, Iterator, Sequence
from typing import overload


class Playlist(Sequence[str]):
    """An ordered list of track titles. Sequence gives index, count, __reversed__ for free."""

    def __init__(self, tracks: Iterable[str] = ()) -> None:
        self._tracks = list(tracks)  # copy: the caller's list stays theirs

    def append(self, track: str) -> None:
        self._tracks.append(track)

    def __len__(self) -> int:
        return len(self._tracks)

    @overload
    def __getitem__(self, index: int) -> str: ...
    @overload
    def __getitem__(self, index: slice) -> "Playlist": ...

    def __getitem__(self, index: int | slice) -> "str | Playlist":
        if isinstance(index, slice):
            return Playlist(self._tracks[index])
        if not isinstance(index, int):
            raise TypeError(f"playlist indices must be int or slice, not {type(index).__name__}")
        return self._tracks[index]

    def __contains__(self, title: object) -> bool:
        if not isinstance(title, str):
            return False
        wanted = title.casefold()
        return any(track.casefold() == wanted for track in self._tracks)

    def __iter__(self) -> Iterator[str]:
        return iter(self._tracks)  # a fresh iterator each time: you can loop twice

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Playlist):
            return NotImplemented
        return self._tracks == other._tracks  # defining __eq__ also sets __hash__ = None: mutable, so unhashable

    def __add__(self, other: object) -> "Playlist":
        if not isinstance(other, Playlist):
            return NotImplemented
        return Playlist(self._tracks + other._tracks)

    def __repr__(self) -> str:
        return f"Playlist({self._tracks!r})"
