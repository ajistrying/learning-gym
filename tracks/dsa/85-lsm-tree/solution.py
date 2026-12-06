import bisect
import heapq


class _Tombstone:
    def __repr__(self):
        return "TOMBSTONE"


TOMBSTONE = _Tombstone()  # stored as the value of a deleted key
MISSING = object()  # returned by SSTable.get when the key is not in that table


class SSTable:
    """Immutable sorted run of (key, value) pairs; values may be TOMBSTONE."""

    def __init__(self, items):
        pairs = list(items)
        self.keys = tuple(k for k, _ in pairs)
        self.values = tuple(v for _, v in pairs)

    def get(self, key):
        i = bisect.bisect_left(self.keys, key)
        if i < len(self.keys) and self.keys[i] == key:
            return self.values[i]
        return MISSING

    def __iter__(self):
        return zip(self.keys, self.values)

    def __len__(self) -> int:
        return len(self.keys)


def _tag(run, age):
    for key, value in run:
        yield key, age, value


class LSMTree:
    def __init__(self, memtable_limit: int = 4):
        if memtable_limit < 1:
            raise ValueError("memtable_limit must be >= 1")
        self.memtable_limit = memtable_limit
        self._mem_keys, self._mem_values = [], []  # parallel lists kept sorted by key
        self.sstables = []  # oldest first

    def _write(self, key, value) -> None:
        i = bisect.bisect_left(self._mem_keys, key)
        if i < len(self._mem_keys) and self._mem_keys[i] == key:
            self._mem_values[i] = value
        else:
            self._mem_keys.insert(i, key)
            self._mem_values.insert(i, value)
            if len(self._mem_keys) >= self.memtable_limit:
                self.flush()

    def put(self, key: str, value) -> None:
        self._write(key, value)

    def delete(self, key: str) -> None:
        self._write(key, TOMBSTONE)

    def get(self, key: str, default=None):
        i = bisect.bisect_left(self._mem_keys, key)
        if i < len(self._mem_keys) and self._mem_keys[i] == key:
            value = self._mem_values[i]
            return default if value is TOMBSTONE else value
        for table in reversed(self.sstables):
            value = table.get(key)
            if value is not MISSING:
                return default if value is TOMBSTONE else value
        return default

    def flush(self) -> None:
        if self._mem_keys:
            self.sstables.append(SSTable(zip(self._mem_keys, self._mem_values)))
            self._mem_keys, self._mem_values = [], []

    def _merged(self, runs):
        """runs: newest first. Yield (key, newest value) once per key, tombstones included."""
        tagged = [_tag(run, age) for age, run in enumerate(runs)]
        last = MISSING
        for key, _, value in heapq.merge(*tagged, key=lambda e: (e[0], e[1])):
            if key != last:
                last = key
                yield key, value

    def compact(self) -> None:
        # Safe to drop tombstones: after a full merge nothing older can resurrect the key.
        live = [(k, v) for k, v in self._merged(reversed(self.sstables)) if v is not TOMBSTONE]
        self.sstables = [SSTable(live)] if live else []

    def items(self) -> list:
        runs = [zip(self._mem_keys, self._mem_values), *reversed(self.sstables)]
        return [(k, v) for k, v in self._merged(runs) if v is not TOMBSTONE]
