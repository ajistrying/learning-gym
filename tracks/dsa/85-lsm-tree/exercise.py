import bisect  # noqa: F401
import heapq  # noqa: F401


class _Tombstone:
    def __repr__(self):
        return "TOMBSTONE"


TOMBSTONE = _Tombstone()  # stored as the value of a deleted key
MISSING = object()  # returned by SSTable.get when the key is not in that table


class SSTable:
    """Immutable sorted run of (key, value) pairs; values may be TOMBSTONE."""

    def __init__(self, items):
        raise NotImplementedError

    def get(self, key):
        raise NotImplementedError

    def __iter__(self):
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError


class LSMTree:
    def __init__(self, memtable_limit: int = 4):
        raise NotImplementedError

    def put(self, key: str, value) -> None:
        raise NotImplementedError

    def delete(self, key: str) -> None:
        raise NotImplementedError

    def get(self, key: str, default=None):
        raise NotImplementedError

    def flush(self) -> None:
        raise NotImplementedError

    def compact(self) -> None:
        raise NotImplementedError

    def items(self) -> list:
        raise NotImplementedError
