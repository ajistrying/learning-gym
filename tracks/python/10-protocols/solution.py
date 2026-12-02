import math
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


class SupportsArea(Protocol):
    def area(self) -> float: ...


@dataclass
class Circle:
    radius: float

    def area(self) -> float:
        return math.pi * self.radius**2


@dataclass
class Square:
    side: float

    def area(self) -> float:
        return self.side**2


def total_area(shapes: Iterable[SupportsArea]) -> float:
    return sum(s.area() for s in shapes)


def largest(shapes: Iterable[SupportsArea]) -> SupportsArea | None:
    return max(shapes, key=lambda s: s.area(), default=None)


@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...


def close_all(objects: Iterable[object]) -> int:
    closed = 0
    for obj in objects:
        if isinstance(obj, Closeable):
            obj.close()
            closed += 1
    return closed
