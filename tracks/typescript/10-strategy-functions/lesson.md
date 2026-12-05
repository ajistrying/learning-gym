# Strategy: records of functions

A `switch` over a method name works until the fourth variant, then every new one means editing the
function, re-testing all the others, and hoping nobody typos `"expres"` (a `string` parameter accepts it).

The **strategy pattern** pulls each variant out behind one interface, so the code that *uses* a strategy
never changes when you add one. The Gang-of-Four version is a class hierarchy:

```ts
interface ShippingStrategy { cost(order: Order): number }
class Standard implements ShippingStrategy { cost(o: Order) { return 500 + 100 * o.weightKg } }
```

When the interface has one method and no state, the class is ceremony. A function type *is* that
interface:

```ts
type ShippingStrategy = (order: Order) => number
const shipping = {
  standard: (order) => 500 + 100 * order.weightKg,
  // ...
} satisfies Record<string, ShippingStrategy>
type ShippingMethod = keyof typeof shipping   // "standard" | ...
```

The record is a dispatch table, `satisfies` (05) checks every entry *and* contextually types `order`,
and `ShippingMethod` is derived from it (04), so adding an entry updates the type everywhere.

Configuration goes in a **closure**: a function that takes settings and returns a strategy
(`freeOver(5000, shipping.express)`). Because strategies share one type, they compose like decorators.

Reach for a class when a strategy has state that changes between calls (a round-robin picker, a cache)
or several methods that belong together. That's the same rule as python/13-strategy.

## Your task

Refactor `exercise.ts` (amounts in cents):

1. Export `type ShippingStrategy = (order: Order) => number` and a `shipping` record with three strategies:
   `standard` 500 + 100 per kg, `express` 1500 + 200 per kg, `pickup` a flat 800.
2. Derive `ShippingMethod` from `shipping`'s keys, and make `shippingCost(order, method)` a lookup (no
   `switch`).
3. `cheapestMethod(order): ShippingMethod`: the cheapest method; on a tie, the one listed first in `shipping`.
4. `freeOver(threshold, strategy): ShippingStrategy`: a new strategy that costs 0 when
   `order.subtotal >= threshold`, else whatever `strategy` charges.

Tip: `Object.keys(obj)` is typed `string[]` on purpose (an object may have more keys than its type says);
you'll need one small, justified cast or a different way to iterate. And since `satisfies` keeps the exact
inferred type, write `pickup: (_order) => 800`, not `() => 800`, or `shipping.pickup(order)` won't compile.

## How this connects

Uses TS 04 (derived types), TS 05 (`satisfies`) and TS 09 (code against an interface, here a function
type). Python equivalent: python/13-strategy (dict of callables, closures as configured strategies).
Refactoring.Guru's "Replace Conditional with Polymorphism" is this refactor in class form.
