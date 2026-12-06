import hashlib
import heapq
import math


class CountMinSketch:
    def __init__(self, width: int, depth: int):
        if width < 1 or depth < 1:
            raise ValueError("width and depth must be >= 1")
        self.width, self.depth = width, depth
        self.table = [[0] * width for _ in range(depth)]
        self.total = 0

    @classmethod
    def from_error(cls, epsilon: float, delta: float) -> "CountMinSketch":
        return cls(math.ceil(math.e / epsilon), math.ceil(math.log(1 / delta)))

    def _columns(self, item: str) -> list[int]:
        d = hashlib.blake2b(item.encode(), digest_size=16).digest()
        h1, h2 = int.from_bytes(d[:8], "big"), int.from_bytes(d[8:], "big") | 1
        return [(h1 + row * h2) % self.width for row in range(self.depth)]

    def add(self, item: str, count: int = 1) -> None:
        if count < 0:
            raise ValueError("count must be >= 0")
        self.total += count
        for row, col in enumerate(self._columns(item)):
            self.table[row][col] += count

    def estimate(self, item: str) -> int:
        return min(self.table[row][col] for row, col in enumerate(self._columns(item)))


class TopK:
    def __init__(self, k: int, width: int = 2000, depth: int = 5):
        self.k = k
        self.sketch = CountMinSketch(width, depth)
        self._heap = []  # (estimate, item) min-heap of the current top k
        self._members = {}  # item -> its entry in _heap

    def add(self, item: str) -> None:
        self.sketch.add(item)
        est = self.sketch.estimate(item)
        entry = self._members.get(item)
        if entry is not None:
            entry[0] = est
            heapq.heapify(self._heap)  # O(k): fine for a small k
        elif len(self._heap) < self.k:
            entry = self._members[item] = [est, item]
            heapq.heappush(self._heap, entry)
        elif est > self._heap[0][0]:
            entry = self._members[item] = [est, item]
            evicted = heapq.heapreplace(self._heap, entry)
            del self._members[evicted[1]]

    def top(self) -> list[tuple[str, int]]:
        return [(item, est) for est, item in sorted(self._heap, key=lambda e: (-e[0], e[1]))]
