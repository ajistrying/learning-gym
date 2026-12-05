# Refactoring rep: data clumps → introduce a dataclass

**The smell.** `room, day, start, end` appear together in every signature, every tuple unpacking
and every call. `overlaps` takes eight positional arguments. When the same group of values always
travels together, it is an object that hasn't been named yet.

**Why it hurts.** Eight positional arguments of compatible types is a bug magnet: swap `start_b`
and `end_b` and nothing complains. Rules about the group (a booking can't end before it starts)
have no home, so they're checked everywhere or nowhere. Adding a field (a `host`) means editing
every signature.

**The move: introduce parameter object / extract class**
1. Create a `@dataclass(frozen=True)` with the clump's fields, in a sensible order. Frozen makes
   it a value: safe to share, hashable, comparable with `==`.
2. Make the *producer* return it (`parse_booking` returns a `Booking`, not a tuple).
3. Change consumers one at a time to take the object. Each `f(a, b, c, d)` becomes `f(booking)`.
4. Now look at the functions that *only* use the clump: they belong on the class as methods
   (`overlaps` takes two bookings, so it becomes `a.overlaps(b)`).
5. Put the invariant where the data is born: `__post_init__` runs on every construction, so no
   invalid `Booking` can exist anywhere downstream.

## Your task (`exercise.py`)
`conflict_report(rows)` returns exactly the same lines as today, and:

1. `Booking` is a frozen dataclass with fields, in order, `room: str`, `day: str`, `start: int`,
   `end: int` (minutes since midnight).
2. `parse_booking(row) -> Booking`.
3. `Booking.overlaps(other) -> bool` and `Booking.describe() -> str` (`"Ada 2026-03-02 09:00-10:00"`).
4. No function or method in the module takes more than 3 parameters (counting `self`; the
   generated `Booking.__init__` is exempt). The test inspects every function and class method.
5. **New rule:** a booking whose `end <= start` raises `ValueError` when constructed, so
   `conflict_report` raises it for such a row.

## How this connects
- **01-dataclasses**: frozen dataclasses and `__post_init__`; here they emerge from a smell.
- **16-kata-primitive-obsession** and **30-kata-flag-arguments**: same family (introduce parameter
  object), bigger scale.
- **47-rep-hide-delegate**: once data has a home, behaviour should move there instead of being
  reached into.
