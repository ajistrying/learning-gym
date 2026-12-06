import hashlib  # noqa: F401
import math  # noqa: F401


def optimal_params(n: int, p: float) -> tuple[int, int]:
    """Return (m bits, k hash functions) for n items at false-positive rate p."""
    raise NotImplementedError


class BloomFilter:
    def __init__(self, capacity: int, error_rate: float):
        raise NotImplementedError

    def _indexes(self, item: str) -> list[int]:
        raise NotImplementedError

    def add(self, item: str) -> None:
        raise NotImplementedError

    def __contains__(self, item: str) -> bool:
        raise NotImplementedError


class CountingBloomFilter:
    """Stretch: same idea with a counter per slot, so items can be removed."""

    def __init__(self, capacity: int, error_rate: float):
        raise NotImplementedError

    def add(self, item: str) -> None:
        raise NotImplementedError

    def remove(self, item: str) -> None:
        raise NotImplementedError

    def __contains__(self, item: str) -> bool:
        raise NotImplementedError
