import hashlib  # noqa: F401
import heapq  # noqa: F401
import math  # noqa: F401


class CountMinSketch:
    def __init__(self, width: int, depth: int):
        raise NotImplementedError

    @classmethod
    def from_error(cls, epsilon: float, delta: float) -> "CountMinSketch":
        raise NotImplementedError

    def add(self, item: str, count: int = 1) -> None:
        raise NotImplementedError

    def estimate(self, item: str) -> int:
        raise NotImplementedError


class TopK:
    def __init__(self, k: int, width: int = 2000, depth: int = 5):
        raise NotImplementedError

    def add(self, item: str) -> None:
        raise NotImplementedError

    def top(self) -> list[tuple[str, int]]:
        raise NotImplementedError
