import math
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


class Shape:
    def area(self) -> float:
        raise NotImplementedError


@dataclass
class Circle(Shape):  # TODO: no base class needed once you have a Protocol
    radius: float

    def area(self) -> float:
        return math.pi * self.radius**2


# TODO: SupportsArea, Square, total_area, largest, Closeable, close_all (see lesson.md)
