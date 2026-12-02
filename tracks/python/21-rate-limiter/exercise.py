import time
from collections.abc import Callable
from typing import Protocol


class RateLimiter(Protocol):
    def allow(self, key: str) -> bool: ...


class TokenBucket:
    def __init__(self, capacity: int, refill_rate: float,
                 clock: Callable[[], float] = time.monotonic) -> None:
        raise NotImplementedError

    def allow(self, key: str) -> bool:
        raise NotImplementedError


class SlidingWindowLog:
    def __init__(self, limit: int, window: float,
                 clock: Callable[[], float] = time.monotonic) -> None:
        raise NotImplementedError

    def allow(self, key: str) -> bool:
        raise NotImplementedError
