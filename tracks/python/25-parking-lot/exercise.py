from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import IntEnum
from typing import Protocol


class LotFullError(Exception):
    """No free spot fits the vehicle."""


# TODO: Size, Vehicle, Spot, Ticket, PricingStrategy, HourlyPricing, FlatPricing (see lesson.md)


class ParkingLot:
    def __init__(self, spots: Iterable["Spot"], pricing: "PricingStrategy",
                 clock: Callable[[], datetime] = datetime.now) -> None:
        raise NotImplementedError

    def park(self, vehicle: "Vehicle") -> "Ticket":
        raise NotImplementedError

    def leave(self, ticket: "Ticket") -> int:
        raise NotImplementedError

    def available(self, size: "Size") -> int:
        raise NotImplementedError
