# Rep: data clump to an object type

`checkIn, checkOut` always travel together. Every function receives the pair, every function
re-validates it (copy-pasted), and `overlaps(aIn, aOut, bIn, bOut)` takes four strings in a row:
swap two and you get a silent double booking. Fowler's test for a **data clump**: delete one of the
values; if the other no longer makes sense alone, they're one concept that deserves a name.

The refactoring, *Introduce Parameter Object*:

1. Name the concept: `type Stay = { readonly checkIn: string; readonly checkOut: string }`.
2. Give it **one constructor** that validates: `stay(checkIn, checkOut): Stay` throws a
   `RangeError` for unparseable dates or check-out not after check-in. Every other function can
   then trust any `Stay` it receives, so the duplicated checks disappear.
3. Change signatures to take the object: `nights(s)`, `price(s, rate)`, `overlaps(a, b)`.

`readonly` keeps a validated stay valid: nobody can set `checkOut` before `checkIn` afterwards.

Once the concept has a name, behaviour gravitates to it, which is why the new requirement below is a
one-liner.

## Your task

In `exercise.ts`:

- export `type Stay = { readonly checkIn: string; readonly checkOut: string }` and
  `stay(checkIn: string, checkOut: string): Stay`, the only place that validates (same `RangeError`s
  as the legacy code);
- `nights(s: Stay)`, `price(s: Stay, nightlyRate: number)`, `overlaps(a: Stay, b: Stay)`, with the
  pinned results unchanged (the tests check each function's arity: 1, 2 and 2 parameters);
- **new:** `isAvailable(requested: Stay, booked: readonly Stay[]): boolean`.

## How this connects

- **TS 08 (branded types)** and **TS 06 (parse, don't validate)**: `stay()` is a small parser; a
  brand would additionally stop people building a `Stay` literal without it.
- **Long parameter list** (another rep in this module) is the cousin smell: there the parameters are
  unrelated options; here they are one concept.
- In the Python track, the **data clumps** rep in *Refactoring reps* introduces a frozen dataclass
  the same way.
