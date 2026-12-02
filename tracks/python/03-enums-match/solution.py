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


class OrderStatus(StrEnum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


def next_status(status: OrderStatus, event: str) -> OrderStatus:
    match (status, event):
        case (OrderStatus.PENDING, "pay"):
            return OrderStatus.PAID
        case (OrderStatus.PAID, "ship"):
            return OrderStatus.SHIPPED
        case (OrderStatus.PENDING | OrderStatus.PAID, "cancel"):
            return OrderStatus.CANCELLED
        case _:
            raise ValueError(f"cannot {event!r} an order that is {status}")


def area(shape: Circle | Rect) -> float:
    match shape:
        case Circle(radius=r):
            return math.pi * r * r
        case Rect(w=w, h=h):
            return w * h
        case _:
            raise TypeError(f"unknown shape: {shape!r}")


def parse_command(text: str) -> tuple:
    match text.split():
        case ["go", direction]:
            return ("move", direction)
        case ["quit" | "exit"]:
            return ("quit",)
        case ["take", first, *rest]:
            return ("take", [first, *rest])
        case _:
            return ("unknown",)
