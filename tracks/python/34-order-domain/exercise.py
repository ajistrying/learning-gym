"""Order pipeline, part 1: the domain model. No I/O, only rules."""

from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from enum import Enum
from functools import total_ordering

CENT = Decimal("0.01")


class OrderError(Exception):
    """A business rule about orders was broken."""


class InvalidTransition(OrderError):
    """The order's status does not allow this step."""


class CurrencyMismatch(ValueError):
    """Two amounts in different currencies were combined."""


# TODO: Money, LineItem, OrderStatus, Order (see lesson.md)
