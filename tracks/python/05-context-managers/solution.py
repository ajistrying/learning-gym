import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

_MISSING = object()


class Timer:
    def __init__(self, clock: Callable[[], float] = time.perf_counter) -> None:
        self._clock = clock
        self._start = 0.0
        self.elapsed: float | None = None

    def __enter__(self) -> "Timer":
        self._start = self._clock()
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.elapsed = self._clock() - self._start


@contextmanager
def temp_attr(obj: object, name: str, value: Any) -> Iterator[None]:
    old = getattr(obj, name, _MISSING)
    setattr(obj, name, value)
    try:
        yield
    finally:
        if old is _MISSING:
            delattr(obj, name)
        else:
            setattr(obj, name, old)


class Transaction:
    def __init__(self, store: dict) -> None:
        self._store = store
        self._work: dict = {}

    def __enter__(self) -> dict:
        self._work = dict(self._store)
        return self._work

    def __exit__(self, exc_type: type[BaseException] | None, *rest: object) -> None:
        if exc_type is None:
            self._store.clear()
            self._store.update(self._work)
