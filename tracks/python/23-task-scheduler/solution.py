import heapq
from collections.abc import Callable
from dataclasses import dataclass
from itertools import count


@dataclass(frozen=True)
class DeadLetter:
    name: str
    attempts: int
    error: Exception


@dataclass
class _Task:
    name: str
    fn: Callable[[], None]
    priority: int
    attempts: int = 0


class Scheduler:
    def __init__(self, clock: Callable[[], float], max_attempts: int = 3, base_delay: float = 1.0) -> None:
        if max_attempts < 1 or base_delay <= 0:
            raise ValueError("max_attempts must be >= 1 and base_delay > 0")
        self.clock = clock
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.dead_letters: list[DeadLetter] = []
        self._waiting: list[tuple[float, int, _Task]] = []
        self._seq = count()  # FIFO tie-breaker; also means tasks are never compared

    def schedule(self, name: str, fn: Callable[[], None], run_at: float, priority: int = 0) -> None:
        self._push(run_at, _Task(name, fn, priority))

    def pending(self) -> int:
        return len(self._waiting)

    def tick(self) -> list[str]:
        now = self.clock()
        ready: list[tuple[int, int, _Task]] = []
        while self._waiting and self._waiting[0][0] <= now:
            _, seq, task = heapq.heappop(self._waiting)
            heapq.heappush(ready, (-task.priority, seq, task))

        ran = []
        while ready:
            *_, task = heapq.heappop(ready)
            ran.append(task.name)
            try:
                task.fn()
            except Exception as error:
                self._failed(task, error, now)
        return ran

    def _failed(self, task: _Task, error: Exception, now: float) -> None:
        task.attempts += 1
        if task.attempts >= self.max_attempts:
            self.dead_letters.append(DeadLetter(task.name, task.attempts, error))
        else:
            self._push(now + self.base_delay * 2 ** (task.attempts - 1), task)

    def _push(self, run_at: float, task: _Task) -> None:
        heapq.heappush(self._waiting, (run_at, next(self._seq), task))
