# Leveled problem: hotel booking with upgrades and a waitlist

A progressive assessment in four levels: implement `Hotel` in `exercise.ts`, one level at a time,
running the tests as you go (`describe("level 1")` first). The levels build on each other, so the
shape you pick for level 1 decides how painful level 4 is.

**Days and ranges.** Days are integers. A stay `[checkIn, checkOut)` occupies the nights
`checkIn .. checkOut - 1`: a guest leaving on day 5 and one arriving on day 5 don't clash. A range
with `checkIn >= checkOut` is empty and always refused. Two stays overlap when
`a.checkIn < b.checkOut && b.checkIn < a.checkOut`.

## Level 1: rooms and bookings (~20 min)

- `addRoom(roomId, type, price)`: `false` if the id exists.
- `book(guestId, roomId, checkIn, checkOut)`: returns a booking id `"b1"`, `"b2"`, ... (counter
  starts at 1, never reused), or `null` for an unknown room, an empty range, or any overlap with an
  active booking of that room.
- `cancel(bookingId)`: `true` if it was active. Cancelled bookings are gone: they free their nights
  and `getBooking` returns `null` for them.
- `getBooking(bookingId)`: `"guest room checkIn-checkOut"`, e.g. `"ann 101 3-5"`.

## Level 2: search (~20 min)

- `availableRooms(type, checkIn, checkOut)`: ids of rooms of that type free for **every** night,
  sorted by price ascending, ties by room id ascending (plain string comparison). `[]` for an empty
  range or unknown type.
- `bookAny(guestId, type, checkIn, checkOut)`: books the first room `availableRooms` lists, or `null`.
- `guestBookings(guestId)`: the guest's active booking ids sorted by check-in day; same check-in
  keeps booking order (`b2` before `b10`, by creation, not by string).

## Level 3: upgrades and changes (~20 min)

- `setTiers(types)`: room types from lowest to highest, e.g. `["standard", "deluxe", "suite"]`.
  Each call replaces the previous list.
- `bookAny` now **upgrades**: if no room of the requested type is free and that type is in the tier
  list, try each higher tier in order and take the first free room by the level 2 ordering. Never
  downgrade. A type not in the list never upgrades.
- `modify(bookingId, checkIn, checkOut)`: move a booking to new dates **in the same room**. The new
  dates may overlap the booking's own old nights, but not any other booking. On failure (unknown id,
  empty range, clash) nothing changes.

## Level 4: waitlist (~25 min)

- `joinWaitlist(guestId, type, checkIn, checkOut)`: returns an entry id `"w1"`, `"w2"`, ... (`null`
  for an empty range). The entry asks for what `bookAny` would give it, upgrades included.
- **Promotion.** After every successful `cancel`, `modify`, `addRoom` and `joinWaitlist`, walk the
  waiting entries **oldest first** and run `bookAny` for each; every entry that gets a room becomes
  booked. An entry that still doesn't fit is skipped and does not block the entries behind it. One
  pass is enough (a booking can't free nights for anyone).
- So joining when a room is already free books immediately.
- `leaveWaitlist(entryId)`: `true` if it was waiting; it's never promoted afterwards.
- `waitlistStatus(entryId)`: `"waiting N"` where N is the 1-based position among entries still
  waiting, `"booked b7"` with the booking it got, `"left"`, or `null` for an unknown id.

## Design for later levels

- Write **one** overlap check, `isFree(roomId, checkIn, checkOut, ignoreBookingId?)`, and use it from
  `book`, `availableRooms` and `modify`. The optional "ignore" is what lets `modify` overlap its own
  old dates.
- Make `bookAny` the single place that chooses a room. Level 3 upgrades and level 4 promotion then
  both come for free: promotion is just "call `bookAny` for each waiting entry".
- A waitlist entry has three states that carry different data. A discriminated union,
  `{ kind: "waiting" } | { kind: "booked"; bookingId } | { kind: "left" }`, beats a bag of flags and
  makes `waitlistStatus` an exhaustive `switch`.
- Keep id counters separate from collection sizes; cancelled bookings must not free their id.

## How this connects

- **TS 02 (discriminated unions)** and **TS 12 (state machine)**: the waitlist entry lifecycle is a
  tiny state machine (waiting -> booked | left, both final).
- **TS 07 (Result)**: `book` returning `null` hides *why* it failed (unknown room? clash?). A real
  service would return `Result<BookingId, "unknown-room" | "empty-range" | "unavailable">`.
- **TS 18 (repository)**: bookings and rooms are two in-memory collections; the search is a query
  over them that a repository interface could hide.
- **Python leveled problems**: same format; interval overlap shows up in calendar and scheduling
  questions too.
