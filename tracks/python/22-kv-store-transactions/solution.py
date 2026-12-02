from collections import Counter

_ABSENT = object()  # "this key did not exist" in an undo log (None could be a legitimate value)


class NoTransactionError(RuntimeError):
    """Raised by rollback/commit when no transaction is open."""


class KVStore:
    def __init__(self) -> None:
        self._data: dict[str, str] = {}
        self._counts: Counter[str] = Counter()
        self._undo: list[dict[str, object]] = []  # one log per open transaction, innermost last

    def get(self, key: str) -> str | None:
        return self._data.get(key)

    def count(self, value: str) -> int:
        return self._counts[value]

    def set(self, key: str, value: str) -> None:
        self._remember(key)
        self._write(key, value)

    def delete(self, key: str) -> None:
        if key in self._data:
            self._remember(key)
            self._write(key, _ABSENT)

    def begin(self) -> None:
        self._undo.append({})

    def rollback(self) -> None:
        if not self._undo:
            raise NoTransactionError("rollback without begin")
        for key, original in self._undo.pop().items():
            self._write(key, original)

    def commit(self) -> None:
        if not self._undo:
            raise NoTransactionError("commit without begin")
        self._undo.clear()  # changes are already applied; just forget how to undo them

    def _remember(self, key: str) -> None:
        if self._undo:
            self._undo[-1].setdefault(key, self._data.get(key, _ABSENT))

    def _write(self, key: str, value: object) -> None:
        """The only place that mutates data, so the count index cannot drift."""
        old = self._data.pop(key, _ABSENT)
        if old is not _ABSENT:
            self._counts[old] -= 1
            if not self._counts[old]:
                del self._counts[old]
        if value is not _ABSENT:
            self._data[key] = value
            self._counts[value] += 1
