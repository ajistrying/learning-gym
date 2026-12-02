# Design interview: parking lot

## The prompt
> "Design a parking lot." (Yes, that's the whole prompt. The vagueness is the test.)

The classic object-oriented design question. Interviewers watch whether you scope it down, name
the domain objects well, and keep responsibilities apart instead of writing one `ParkingLot` class
that does everything.

## Clarify first
- *What vehicles and spots?* Three sizes: small, medium, large. A vehicle fits any spot of **its
  size or larger** (a motorbike may take a large spot; a van may not take a small one).
- *Which spot do we give?* The **smallest** free spot that fits, to keep big spots for big vehicles.
  Among equal sizes, the spot listed first when the lot was built.
- *What does a driver get?* A ticket on entry; they hand it back on exit and pay.
- *How is the fee computed?* It varies by lot, so it's a pluggable **pricing strategy**. We ship
  two: hourly (per started hour, minimum one hour, rate depends on vehicle size) and flat.
- *Multiple floors, payments, displays?* Out of scope; mention them as extensions.

## Design sketch
```
Size (IntEnum)    Vehicle(plate, size)    Spot(id, size)    Ticket(id, plate, spot_id, entered_at)
       \_____________ frozen dataclasses: plain data, no behaviour that needs dependencies _____/

ParkingLot(spots, pricing, clock)
   ├── allocation: smallest free fitting spot
   ├── occupancy:  ticket id -> (ticket, vehicle)
   └── pricing ──► PricingStrategy (Protocol): fee(vehicle, duration) -> cents
                      ├── HourlyPricing(rates per Size)
                      └── FlatPricing(amount)
```
- Value objects are frozen dataclasses; sizes are an `IntEnum` so "fits" is `spot.size >= vehicle.size`.
- Fees are **integer cents**, never floats.
- The lot coordinates; it doesn't know any pricing rule. Time comes from an injected clock.

## Your task (`exercise.py`)
1. `Size(IntEnum)`: `SMALL = 1`, `MEDIUM = 2`, `LARGE = 3`.
2. Frozen dataclasses: `Vehicle(plate: str, size: Size)`, `Spot(id: str, size: Size)`,
   `Ticket(id: str, plate: str, spot_id: str, entered_at: datetime)`.
3. `PricingStrategy`: a `typing.Protocol` with `fee(self, vehicle: Vehicle, duration: timedelta) -> int`.
4. `HourlyPricing(rates: Mapping[Size, int])`: `rates[vehicle.size]` per **started** hour, at least
   one hour (0 min → 1 h, 60 min → 1 h, 61 min → 2 h).
5. `FlatPricing(amount: int)`: always `amount`.
6. `LotFullError`: given in the stub.
7. `ParkingLot(spots: Iterable[Spot], pricing: PricingStrategy, clock: Callable[[], datetime] = datetime.now)`.
   Duplicate spot ids raise `ValueError`.
   - `park(vehicle: Vehicle) -> Ticket`: allocate the smallest free fitting spot (ties: earliest in
     `spots`), stamped with `clock()`. Ticket ids are unique within the lot. Raise `LotFullError` if
     no free spot fits, `ValueError` if that plate is already parked.
   - `leave(ticket: Ticket) -> int`: free the spot and return `pricing.fee(vehicle, clock() -
     ticket.entered_at)`. A ticket that is not currently active (already used, or never issued by
     this lot) raises `KeyError`. Look tickets up by `ticket.id`.
   - `available(size: Size) -> int`: the number of free spots of **exactly** that size.

## Follow-ups an interviewer asks
- **Concurrency.** Two cars at two gates must not get the same spot: one lock around allocation,
  or in a database a conditional `UPDATE spots SET ticket=? WHERE id=? AND ticket IS NULL`.
- **Scale.** Thousands of spots: keep a free-list (or heap) per size instead of scanning, making
  `park` O(log n).
- **Multi-level, EV chargers, reservations.** New spot attributes and a smarter allocation strategy
  (itself injectable), not a bigger `ParkingLot`.
- **Lost tickets.** Look up by plate (licence-plate cameras) and charge a daily maximum.
