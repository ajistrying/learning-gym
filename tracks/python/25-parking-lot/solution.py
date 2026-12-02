import math
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import IntEnum
from itertools import count
from typing import Protocol

HOUR = timedelta(hours=1)


class LotFullError(Exception):
    """No free spot fits the vehicle."""


class Size(IntEnum):
    SMALL = 1
    MEDIUM = 2
    LARGE = 3


@dataclass(frozen=True)
class Vehicle:
    plate: str
    size: Size


@dataclass(frozen=True)
class Spot:
    id: str
    size: Size

    def fits(self, vehicle: Vehicle) -> bool:
        return self.size >= vehicle.size


@dataclass(frozen=True)
class Ticket:
    id: str
    plate: str
    spot_id: str
    entered_at: datetime


class PricingStrategy(Protocol):
    def fee(self, vehicle: Vehicle, duration: timedelta) -> int: ...


@dataclass(frozen=True)
class HourlyPricing:
    rates: Mapping[Size, int]

    def fee(self, vehicle: Vehicle, duration: timedelta) -> int:
        return max(1, math.ceil(duration / HOUR)) * self.rates[vehicle.size]


@dataclass(frozen=True)
class FlatPricing:
    amount: int

    def fee(self, vehicle: Vehicle, duration: timedelta) -> int:
        return self.amount


class ParkingLot:
    def __init__(self, spots: Iterable[Spot], pricing: PricingStrategy,
                 clock: Callable[[], datetime] = datetime.now) -> None:
        self._spots = list(spots)
        if len({s.id for s in self._spots}) != len(self._spots):
            raise ValueError("duplicate spot id")
        self.pricing = pricing
        self.clock = clock
        self._free: set[str] = {s.id for s in self._spots}
        self._active: dict[str, tuple[Ticket, Vehicle]] = {}
        self._ids = count(1)

    def park(self, vehicle: Vehicle) -> Ticket:
        if any(t.plate == vehicle.plate for t, _ in self._active.values()):
            raise ValueError(f"{vehicle.plate} is already parked")
        candidates = [s for s in self._spots if s.id in self._free and s.fits(vehicle)]
        if not candidates:
            raise LotFullError(f"no free spot for a {vehicle.size.name.lower()} vehicle")
        # shortcut: linear scan per park; keep a free heap per size if lots get large.
        spot = min(candidates, key=lambda s: s.size)  # min() keeps the first of equal sizes
        self._free.remove(spot.id)
        ticket = Ticket(f"T{next(self._ids)}", vehicle.plate, spot.id, self.clock())
        self._active[ticket.id] = (ticket, vehicle)
        return ticket

    def leave(self, ticket: Ticket) -> int:
        issued, vehicle = self._active.pop(ticket.id)  # KeyError if unknown or already used
        self._free.add(issued.spot_id)
        return self.pricing.fee(vehicle, self.clock() - issued.entered_at)

    def available(self, size: Size) -> int:
        return sum(1 for s in self._spots if s.size == size and s.id in self._free)
