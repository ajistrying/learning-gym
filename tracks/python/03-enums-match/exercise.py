import math
from dataclasses import dataclass
from enum import StrEnum


@dataclass(frozen=True)
class Circle:
    radius: float


@dataclass(frozen=True)
class Rect:
    w: float
    h: float


# TODO: OrderStatus, next_status, area, parse_command (see lesson.md)
