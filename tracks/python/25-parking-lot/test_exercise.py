import dataclasses
from datetime import datetime, timedelta
from typing import Protocol

import pytest

from exercise import (FlatPricing, HourlyPricing, LotFullError, ParkingLot, PricingStrategy, Size, Spot,
                      Ticket, Vehicle)

T0 = datetime(2026, 3, 14, 9, 0)
RATES = {Size.SMALL: 100, Size.MEDIUM: 200, Size.LARGE: 400}


class FakeClock:
    def __init__(self, now: datetime = T0):
        self.now = now

    def __call__(self) -> datetime:
        return self.now

    def advance(self, **kwargs) -> None:
        self.now += timedelta(**kwargs)


def make_lot(clock, pricing=None, spots=None):
    spots = spots or [Spot("L1", Size.LARGE), Spot("S1", Size.SMALL), Spot("M1", Size.MEDIUM),
                      Spot("S2", Size.SMALL)]
    return ParkingLot(spots, pricing or HourlyPricing(RATES), clock=clock)


bike = Vehicle("BIKE-1", Size.SMALL)
car = Vehicle("CAR-1", Size.MEDIUM)
van = Vehicle("VAN-1", Size.LARGE)


def test_domain_objects_are_frozen_and_sizes_ordered():
    assert Size.SMALL < Size.MEDIUM < Size.LARGE
    with pytest.raises(dataclasses.FrozenInstanceError):
        car.plate = "X"
    with pytest.raises(dataclasses.FrozenInstanceError):
        Spot("A", Size.SMALL).size = Size.LARGE
    assert Protocol in PricingStrategy.__mro__


def test_park_issues_ticket_with_clock_time():
    clock = FakeClock()
    lot = make_lot(clock)
    t = lot.park(car)
    assert isinstance(t, Ticket)
    assert (t.plate, t.spot_id, t.entered_at) == ("CAR-1", "M1", T0)


def test_smallest_fitting_spot_first_then_listing_order():
    lot = make_lot(FakeClock())
    assert lot.park(Vehicle("b1", Size.SMALL)).spot_id == "S1"
    assert lot.park(Vehicle("b2", Size.SMALL)).spot_id == "S2"
    assert lot.park(Vehicle("b3", Size.SMALL)).spot_id == "M1"   # smalls full: next size up
    assert lot.park(Vehicle("b4", Size.SMALL)).spot_id == "L1"
    with pytest.raises(LotFullError):
        lot.park(Vehicle("b5", Size.SMALL))


def test_large_vehicle_never_takes_smaller_spot():
    lot = make_lot(FakeClock())
    assert lot.park(van).spot_id == "L1"
    with pytest.raises(LotFullError):
        lot.park(Vehicle("VAN-2", Size.LARGE))
    assert lot.park(car).spot_id == "M1"           # smaller vehicles still fit elsewhere
    with pytest.raises(LotFullError):
        lot.park(Vehicle("CAR-2", Size.MEDIUM))


def test_available_counts_exact_size():
    lot = make_lot(FakeClock())
    assert [lot.available(s) for s in Size] == [2, 1, 1]
    t = lot.park(van)
    assert [lot.available(s) for s in Size] == [2, 1, 0]
    lot.leave(t)
    assert [lot.available(s) for s in Size] == [2, 1, 1]


def test_hourly_fee_per_started_hour_with_minimum():
    clock = FakeClock()
    lot = make_lot(clock)
    t = lot.park(car)
    assert lot.leave(t) == 200                     # 0 minutes -> 1 hour
    t = lot.park(car)
    clock.advance(minutes=60)
    assert lot.leave(t) == 200
    t = lot.park(van)
    clock.advance(minutes=61)
    assert lot.leave(t) == 800                     # 2 started hours at the large rate


def test_hourly_pricing_directly():
    p = HourlyPricing(RATES)
    assert p.fee(bike, timedelta(hours=3)) == 300
    assert p.fee(bike, timedelta(hours=3, seconds=1)) == 400


def test_flat_pricing_and_strategy_is_pluggable():
    clock = FakeClock()
    lot = make_lot(clock, pricing=FlatPricing(1500))
    t = lot.park(van)
    clock.advance(hours=30)
    assert lot.leave(t) == 1500

    class Recording:
        def __init__(self):
            self.calls = []

        def fee(self, vehicle, duration):
            self.calls.append((vehicle, duration))
            return 7

    rec = Recording()
    lot = make_lot(clock, pricing=rec)
    t = lot.park(bike)
    clock.advance(minutes=95)
    assert lot.leave(t) == 7
    assert rec.calls == [(bike, timedelta(minutes=95))]


def test_leave_frees_the_spot_and_tickets_are_single_use():
    lot = make_lot(FakeClock(), spots=[Spot("only", Size.MEDIUM)])
    t = lot.park(car)
    with pytest.raises(LotFullError):
        lot.park(bike)
    lot.leave(t)
    with pytest.raises(KeyError):
        lot.leave(t)
    t2 = lot.park(bike)
    assert t2.spot_id == "only" and t2.id != t.id


def test_unknown_ticket_is_rejected():
    lot = make_lot(FakeClock())
    lot.park(car)
    with pytest.raises(KeyError):
        lot.leave(Ticket("forged", "CAR-1", "M1", T0))


def test_same_plate_cannot_park_twice():
    lot = make_lot(FakeClock())
    t = lot.park(car)
    with pytest.raises(ValueError):
        lot.park(Vehicle("CAR-1", Size.MEDIUM))
    lot.leave(t)
    lot.park(car)                                  # fine after leaving


def test_ticket_ids_are_unique():
    lot = make_lot(FakeClock())
    ids = {lot.park(Vehicle(f"p{i}", Size.SMALL)).id for i in range(4)}
    assert len(ids) == 4


def test_duplicate_spot_ids_rejected():
    with pytest.raises(ValueError):
        ParkingLot([Spot("A", Size.SMALL), Spot("A", Size.LARGE)], FlatPricing(1), clock=FakeClock())
