"""A least-recently-used cache. Read-only: you write tests for this in exercise.py."""
from collections.abc import Hashable


class LRUCache:
    """A key -> value cache holding at most `capacity` keys (`capacity` >= 1, otherwise ValueError).

    - `get(key, default=None)`: the value, or `default` on a miss. A hit makes the key the most
      recently used; a miss changes nothing.
    - `put(key, value)`: insert or overwrite; either way the key becomes the most recently used.
      Inserting a NEW key into a full cache first evicts the least recently used key.
      Overwriting an existing key never evicts anything.
    - `delete(key) -> bool`: remove the key if present; returns whether it was.
    - `len(cache)`, `key in cache`: size and membership. Neither changes recency.
    - `keys()`: the keys from least to most recently used.
    """

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError(f"capacity must be >= 1, got {capacity}")
        self.capacity = capacity
        self._data: dict = {}
        self._order: list = []  # least recently used first
        self._last = (object(), None)  # (key, value) of the last get: fast path for repeated reads

    def _touch(self, key: Hashable) -> None:
        self._order.remove(key)
        self._order.append(key)

    def get(self, key: Hashable, default=None):
        if key == self._last[0]:
            return self._last[1]
        if key not in self._data:
            return default
        self._touch(key)
        self._last = (key, self._data[key])
        return self._data[key]

    def put(self, key: Hashable, value) -> None:
        if key in self._data:
            self._touch(key)
        else:
            if len(self._data) >= self.capacity:
                oldest = self._order.pop(0)
                del self._data[oldest]
            self._order.append(key)
        self._data[key] = value

    def delete(self, key: Hashable) -> bool:
        if key not in self._data:
            return False
        del self._data[key]
        self._order.remove(key)
        return True

    def __len__(self) -> int:
        return len(self._data)

    def __contains__(self, key: Hashable) -> bool:
        return key in self._data

    def keys(self) -> list:
        return list(self._order)
