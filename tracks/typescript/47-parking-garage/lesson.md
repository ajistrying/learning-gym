# Leveled problem: parking garage billing

A garage with three spot sizes, maintenance closures and billing reports, in four levels.
Implement `ParkingGarage` in `exercise.ts`; earlier levels' tests must keep passing as you add
later ones. Timestamps are seconds and never decrease between calls; money is integer **cents**
(never floats for money).

## Level 1: enter, exit, pay (~15 min)

- `new ParkingGarage({ small, medium, large })`: that many spots of each size.
- `enter(timestamp, plate, size)`: park in a free spot **of the same size**. `false` if the plate is
  already inside or no such spot is free.
- `exit(timestamp, plate)`: frees the spot and returns the fee; `null` if the plate isn't inside.
- Fee: hourly rate by **vehicle** size (small 100, medium 200, large 300 cents) times the number of
  **started** hours, with at least one hour: 3600 s is 1 hour, 3601 s is 2.
- `free(size)`: free spots of exactly that size.

## Level 2: spot assignment (~20 min)

- Spots have ids: small `"S1"`, `"S2"`, ..., medium `"M1"`, ..., large `"L1"`, ...
- `enter` now takes the **smallest size that fits** and, within it, the **lowest-numbered** free
  spot (`S2` before `S10`). Small fits small, medium or large; medium fits medium or large; large
  fits only large. So a small car goes to `M1` when every small spot is taken.
- The fee still depends on the vehicle's size, not the spot's.
- `spotOf(plate)`: the spot id of a parked plate, else `null`.

## Level 3: maintenance (~20 min)

Each spot is a little state machine:

| from \ call | `closeSpot`   | `openSpot`      | vehicle enters | vehicle exits |
|-------------|---------------|-----------------|----------------|---------------|
| `free`      | `closed`      | refused         | `occupied`     |               |
| `occupied`  | `closing`     | refused         |                | `free`        |
| `closing`   | refused       | `occupied`      |                | `closed`      |
| `closed`    | refused       | `free`          |                |               |

- `closeSpot` / `openSpot` return `true` when the transition happens, `false` when refused or the spot
  id is unknown. A closing spot keeps its vehicle until it leaves.
- Only `free` spots can be entered, and only `free` spots count in `free(size)`.
- `spotState(spotId)`: the current state, or `null`.

## Level 4: billing rules and reports (~20 min)

The fee rule changes (the level 1 tests still hold, since they use stays between 15 minutes and 10 hours):

- **Grace period**: stays of 900 seconds or less cost 0.
- **Daily cap**: split the stay into whole 24-hour blocks plus a remainder. Each whole block costs
  10 hours' worth; the remainder costs its started hours, capped at 10. A small car for 25 h pays
  10 + 1 = 11 hours = 1100; for 24 h exactly, 1000.
- Every exit records a payment (zero-fee exits too).
- `revenue(from, to)`: sum of fees of exits with `from <= exit timestamp < to`.
- `topCustomers(k)`: up to `k` plates formatted `"plate(cents)"`, by total paid over all their
  exits, highest first, ties by plate ascending. Plates that never exited don't appear; plates that
  only ever paid 0 do.

## Design for later levels

- Put the fee in **one** pure function, `fee(size, seconds)`. Level 4 rewrites that function and
  nothing else.
- Keep spots in one array ordered the way they're handed out (small, medium, large; by number).
  Then assignment is `spots.find(s => s.state === "free" && fits(s.size))` and level 2's ordering,
  including `S2` before `S10`, comes free. Don't derive order by sorting id strings.
- Give each spot a `state` field from level 1 (`"free" | "occupied"`), not a boolean `taken`. Level 3
  then adds two states and a transition table instead of a second and third boolean
  (`taken && closing && !closed`, ...).
- A transition table like `{ free: "closed", occupied: "closing" }` typed as
  `Partial<Record<SpotState, SpotState>>` lets one helper apply both `closeSpot` and `openSpot`.
- Record payments as a list of `{ plate, at, fee }` rather than running totals: both reports are
  simple folds over it, and the next report question won't need a new counter.

## How this connects

- **TS 12 (state machine)**: the spot lifecycle is a state machine. Here the states are a string
  union with a transition table; compare with 12's one-type-per-state approach, which pays off when
  states carry different data.
- **Refactoring.Guru: State**: the OO version would give each state an object with `close()`,
  `open()`, `exit()` methods.
- **TS 02 (discriminated unions)** and **TS 07 (Result)**: `enter` returning `false` could be a
  `Result<SpotId, "already-inside" | "full">`.
- **Python leveled problems**: the order book and banking problems also end with reports over a
  transaction log; same "store events, fold for reports" move.
