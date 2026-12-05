# Kata: replace flags and magic strings with a union

Look at the legacy call sites this kata starts from:

```ts
shippingCost(2, "post", true, false, "")
deliveryDays("courier", false, true, "world")
```

Three smells at once:

- **Boolean flag arguments.** `true, false` says nothing at the call site, and two booleans mean four
  combinations whether or not four make sense. Fowler calls the fix *Remove Flag Argument*.
- **Stringly-typed conditionals.** `method === "post"` against a plain `string`: typos compile, and
  the "unknown method" case is a runtime `throw`.
- **Illegal combinations.** An *express pickup*, a courier to `"world"`, `international: false`
  with `zone: "eu"`. The legacy code quietly ignores some and throws on others.

The refactoring: model **what a shipment is**, not which knobs a function has. Each kind of shipment
gets exactly the fields it needs:

```ts
type Shipment =
  | { method: "pickup" }
  | { method: "post"; weightKg: number; speed: "standard" | "express"; zone: Zone }
  | ...
```

`express: boolean` becomes `speed: "standard" | "express"` (readable, and extendable to a third
speed). `international` + `zone` collapse into one `zone` field, so they can't disagree. A combination
that doesn't exist (courier to "world") is simply not in the type. The `throw`s for "unknown method"
disappear because there's nothing left to be unknown.

Per-value lookups become **tables** instead of `if` chains:
`const surcharge = { domestic: 0, eu: 8, world: 20 } satisfies Record<Zone, number>` fails to
compile if you add a zone and forget its surcharge.

**Work safely:** this is a refactoring, so behaviour must not change. The test file is a
*characterization table*: inputs and outputs recorded from the legacy code. Translate each old case to
its new shape, then change the code until the table passes again.

(The OO alternative is *Replace Conditional with Polymorphism*: one class per shipment kind with
`cost()` and `days()` methods. With a closed set of plain-data variants, a union plus exhaustive
`switch` is the idiomatic TypeScript choice; reach for classes when each variant carries real behaviour.)

## Your task

Refactor `exercise.ts` so that:

- `type Zone = "domestic" | "eu" | "world"`
- `type Shipment =`
  - `{ method: "pickup" }`
  - `| { method: "post"; weightKg: number; speed: "standard" | "express"; zone: Zone }`
  - `| { method: "courier"; weightKg: number; zone: "domestic" | "eu" }`
- `shippingCost(shipment: Shipment): number` and `deliveryDays(shipment: Shipment): number`
  return exactly what the legacy versions returned for the equivalent inputs.

All three are exported. Read the legacy code carefully: the post surcharge and the doubling for
express happen in a specific order.

## How this connects

- **python/15-kata-god-class** and the other Python katas: same discipline (pin behaviour, then
  restructure).
- **Discriminated unions**, **as const / satisfies** from the foundations module, and **TS 12
  (state machine)**: the same "one shape per case" move, applied to legacy code.
- **Strategy** (end of the design module): a table of per-case functions is the next step if each
  method grows real behaviour.
