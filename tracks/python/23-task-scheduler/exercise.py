import heapq
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class DeadLetter:
    name: str
    attempts: int
    error: Exception


class Scheduler:
    def __init__(self, clock: Callable[[], float], max_attempts: int = 3, base_delay: float = 1.0) -> None:
        raise NotImplementedError

    def schedule(self, name: str, fn: Callable[[], None], run_at: float, priority: int = 0) -> None:
        raise NotImplementedError

    def tick(self) -> list[str]:
        raise NotImplementedError

    def pending(self) -> int:
        raise NotImplementedError
