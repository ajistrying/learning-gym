# A state machine where only legal transitions compile

Here's a type you've seen in a hundred codebases:

```ts
type Order = {
  status: "draft" | "placed" | "paid" | "shipped" | "cancelled"
  items: string[]
  placedAt?: Date
  paymentId?: string
  trackingNo?: string
  cancelReason?: string
}
```

It's a **bag of optionals**. It allows `{ status: "shipped" }` with no tracking number, a draft with a
`paymentId`, and `ship(order)` on an order nobody paid for. Every function has to re-check
`if (order.status !== "paid") throw ...` and every reader has to wonder which fields are set
*right now*. Python's dataclass version has the same problem.

The fix: **one type per state**, each holding exactly the data that state guarantees, joined in a
discriminated union.

```ts
type Draft   = { status: "draft"; items: readonly string[] }
type Placed  = { status: "placed"; items: readonly string[]; placedAt: Date }
type Paid    = { status: "paid"; items: readonly string[]; placedAt: Date; paymentId: string }
type Order   = Draft | Placed | Paid | ...
```

Now a **transition is a function from one state type to the next**: `pay(order: Placed, ...): Paid`.
Calling `pay` with a `Draft` doesn't throw at runtime: it doesn't compile. The checks moved from
runtime `if`s into signatures. Code that handles *any* order switches on `status` and the compiler
narrows each branch; a `never` check in the `default` branch makes the switch fail to compile when
someone adds a state and forgets this function.

Transitions return **new objects** (no mutation): an old `Placed` value stays a valid `Placed`.

## Your task

The stub has the bag-of-optionals `Order`. Replace it with these exported types:

- `Draft { status: "draft"; items: readonly string[] }`
- `Placed { status: "placed"; items; placedAt: Date }`
- `Paid { status: "paid"; items; placedAt; paymentId: string }`
- `Shipped { status: "shipped"; items; placedAt; paymentId; trackingNo: string }`
- `Cancelled { status: "cancelled"; items; reason: string }`
- `Order = Draft | Placed | Paid | Shipped | Cancelled`

and implement the transitions (each returns a new object, never mutates its input):

- `newOrder(): Draft` (no items)
- `addItem(order: Draft, item: string): Draft`
- `place(order: Draft, at: Date): Placed`: throws `Error` if the draft has no items
- `pay(order: Placed, paymentId: string): Paid`
- `ship(order: Paid, trackingNo: string): Shipped`
- `cancel(order: Draft | Placed, reason: string): Cancelled` (keeps the items)
- `describe(order: Order): string`, exhaustively:
  `"draft (2 items)"`, `"placed 2026-03-01 (2 items)"` (ISO date), `"paid pay_1"`,
  `"shipped TRK9"`, `"cancelled: changed my mind"`.

## How this connects

- **Discriminated unions** and **narrowing** (TS 01 and the foundations module) are the whole
  mechanism; this is them applied to a lifecycle.
- **Branded types / parse, don't validate**: same idea, "once you hold the type, the check is done".
  A `Paid` value *is* the proof that payment happened.
- In Python you'd write separate frozen dataclasses per state plus `match`; the type checker can
  catch some misuse, but TypeScript makes it the default.
- The Inventory project (17-20) uses a union of stock events in exactly this style.
