# Inventory service, part 1: the domain core

**The project.** Over four parts you'll build a small inventory service: products identified by SKU,
stock that changes through *events* (received, shipped, adjusted), a repository to store them, a
service layer with injected dependencies, and a command router at the edge. Each part's folder carries
the previous parts' finished code, so you can start any part cleanly.

**Part 1 is the core**: pure types and functions, no I/O, no classes needed. Every later layer leans
on the guarantees made here, so this is where "make illegal states unrepresentable" pays most.

**First principles**

- **Branded primitives.** A SKU is a string, but not every string is a SKU. `Brand<string, "Sku">` is
  a string the compiler won't confuse with other strings, and the only way to get one is `parseSku`.
  Same for `Quantity`: a whole number >= 0. After parsing, no function needs to re-check.
- **Expected failures are values.** A bad SKU or overdrawn stock isn't exceptional, it's Tuesday.
  Return `Result<T, DomainError>` with a discriminated error (`kind`), so callers must handle it and
  can switch on what went wrong. Throw only for bugs.
- **Events, not mutable counters.** Stock on hand is *derived*: fold the event history from zero
  (`stockLevel`). Each event type carries exactly its own data, as a discriminated union (TS 12).
  You get an audit trail for free, and the question "what was the stock on May 1st?" stays answerable.
- **Arithmetic loses the brand.** `onHand + change` is a plain `number`. Re-enter the branded world
  through `parseQuantity`, which also gives you the "never negative" rule in one place.

Python equivalent: `NewType("Sku", str)` plus frozen dataclasses per event and a `match` statement.

## Your task (`exercise.ts`)

Keep `Result`, `ok`, `err`, and `DomainError` as given. Then:

1. `type Brand<T, B extends string> = T & { readonly __brand: B }` (exported), and
   `Sku = Brand<string, "Sku">`, `Quantity = Brand<number, "Quantity">`.
2. `parseSku(input)`: trim, uppercase, then require `^[A-Z]{3}-\d{4}$`. Error:
   `{ kind: "invalid-sku", input }` with the *original* input.
3. `parseQuantity(input)`: integers >= 0 only. Error: `{ kind: "invalid-quantity", input }`.
4. Replace the bag-of-optionals `StockEvent` with a union; all variants have `id: string; sku: Sku; at: Date`:
   - `{ type: "received"; qty: Quantity }`
   - `{ type: "shipped"; qty: Quantity; orderId: string }`
   - `{ type: "adjusted"; delta: number; reason: string }` (delta may be negative)
5. `applyEvent(onHand: Quantity, event)`: the new level, or if it would drop below zero
   `{ kind: "insufficient-stock", sku, requested, available: onHand }` where `requested` is the
   number of units taken away.
6. `stockLevel(events)`: fold one SKU's events (oldest first) starting from 0; return the first error.

## How this connects

- **TS 08 (branded types)** and **TS 06 (parse, don't validate)** for `Sku`/`Quantity`.
- **TS 07 (Result)**: same `Result` shape, now with a discriminated error type.
- **TS 12 (state machine)**: one object type per variant, exhaustive `switch` with `never`.
- **python/19-expense-domain** built the same kind of pure core in Python; compare how much of its
  validation moved into types here.
