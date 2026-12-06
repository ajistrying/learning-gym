import hashlib
import math


def optimal_params(n: int, p: float) -> tuple[int, int]:
    """Return (m bits, k hash functions) for n items at false-positive rate p."""
    if n < 1 or not 0 < p < 1:
        raise ValueError("need n >= 1 and 0 < p < 1")
    m = math.ceil(-n * math.log(p) / math.log(2) ** 2)
    k = max(1, round(m / n * math.log(2)))
    return m, k


def _double_hash(item: str, m: int, k: int) -> list[int]:
    d = hashlib.sha256(item.encode()).digest()
    h1 = int.from_bytes(d[:8], "big")
    h2 = int.from_bytes(d[8:16], "big") | 1  # odd, so the stride is never 0
    return [(h1 + i * h2) % m for i in range(k)]


class BloomFilter:
    def __init__(self, capacity: int, error_rate: float):
        self.m, self.k = optimal_params(capacity, error_rate)
        self.bits = bytearray((self.m + 7) // 8)

    def _indexes(self, item: str) -> list[int]:
        return _double_hash(item, self.m, self.k)

    def add(self, item: str) -> None:
        for i in self._indexes(item):
            self.bits[i >> 3] |= 1 << (i & 7)

    def __contains__(self, item: str) -> bool:
        return all(self.bits[i >> 3] & (1 << (i & 7)) for i in self._indexes(item))


class CountingBloomFilter:
    """Stretch: same idea with a counter per slot, so items can be removed."""

    def __init__(self, capacity: int, error_rate: float):
        self.m, self.k = optimal_params(capacity, error_rate)
        self.counts = [0] * self.m

    def add(self, item: str) -> None:
        for i in _double_hash(item, self.m, self.k):
            self.counts[i] += 1

    def remove(self, item: str) -> None:
        idx = _double_hash(item, self.m, self.k)
        if not all(self.counts[i] for i in idx):
            raise KeyError(item)
        for i in idx:
            self.counts[i] -= 1

    def __contains__(self, item: str) -> bool:
        return all(self.counts[i] for i in _double_hash(item, self.m, self.k))
