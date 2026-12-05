from bisect import bisect_right
from dataclasses import dataclass


@dataclass(frozen=True)
class _Cell:
    value: str
    expires_at: int | None = None  # None = never expires

    def alive(self, timestamp: int) -> bool:
        return self.expires_at is None or timestamp < self.expires_at


# A backup stores each cell's *remaining* ttl, so a restore can re-anchor it to the restore time.
_Snapshot = dict[str, dict[str, tuple[str, int | None]]]


class InMemoryDB:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, _Cell]] = {}
        self._backup_times: list[int] = []
        self._backups: list[_Snapshot] = []

    # ---- level 1 ----

    def set(self, timestamp: int, key: str, field: str, value: str) -> None:
        self._put(key, field, _Cell(value))

    def get(self, timestamp: int, key: str, field: str) -> str | None:
        cell = self._live(timestamp, key).get(field)
        return cell.value if cell else None

    def delete(self, timestamp: int, key: str, field: str) -> bool:
        if field not in self._live(timestamp, key):
            return False
        record = self._records[key]
        del record[field]
        if not record:
            del self._records[key]
        return True

    # ---- level 2 ----

    def scan(self, timestamp: int, key: str) -> list[str]:
        return self.scan_by_prefix(timestamp, key, "")

    def scan_by_prefix(self, timestamp: int, key: str, prefix: str) -> list[str]:
        live = self._live(timestamp, key)
        return [f"{f}({live[f].value})" for f in sorted(live) if f.startswith(prefix)]

    # ---- level 3 ----

    def set_with_ttl(self, timestamp: int, key: str, field: str, value: str, ttl: int) -> None:
        self._put(key, field, _Cell(value, timestamp + ttl))

    # ---- level 4 ----

    def backup(self, timestamp: int) -> int:
        snapshot: _Snapshot = {}
        for key in self._records:
            live = self._live(timestamp, key)
            if live:
                snapshot[key] = {
                    f: (c.value, None if c.expires_at is None else c.expires_at - timestamp)
                    for f, c in live.items()
                }
        self._backup_times.append(timestamp)
        self._backups.append(snapshot)
        return len(snapshot)

    def restore(self, timestamp: int, timestamp_to_restore: int) -> bool:
        i = bisect_right(self._backup_times, timestamp_to_restore) - 1
        if i < 0:
            return False
        self._records = {
            key: {f: _Cell(v, None if ttl is None else timestamp + ttl) for f, (v, ttl) in fields.items()}
            for key, fields in self._backups[i].items()
        }
        return True

    # ---- helpers ----

    def _put(self, key: str, field: str, cell: _Cell) -> None:
        self._records.setdefault(key, {})[field] = cell

    def _live(self, timestamp: int, key: str) -> dict[str, _Cell]:
        """The record's fields that have not expired at `timestamp` (the one place that knows about TTL)."""
        return {f: c for f, c in self._records.get(key, {}).items() if c.alive(timestamp)}
