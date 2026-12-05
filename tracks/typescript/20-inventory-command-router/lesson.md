# Inventory service, part 4: command router and a new requirement

**The edge.** Requests arrive as JSON from HTTP, a queue, or a CLI: `unknown` data. The router's job
is to turn that into a typed `Command` **once**, then hand it to the service. Everything inside
already speaks branded `Sku`s and `Quantity`s; this is the last place raw strings exist.

**First principles**

- **Parse at the boundary.** `parseCommand(input: unknown): Result<Command, CommandError>` checks the
  shape (`invalid-command`) and reuses the domain parsers for values (`invalid-sku`,
  `invalid-quantity`), so their rules aren't duplicated. Extra fields are ignored.
- **Commands are a discriminated union.** Each command is data: what the caller wants, not how to do
  it. Dispatching is an exhaustive `switch` mapping each `type` to one service call. Add a command
  and the compiler points at every switch that needs a case.
- **Open for extension, closed for modification.** New requirement from the business: *"alert
  purchasing when a ship or adjust leaves a product at or below its reorder level."* You could edit
  `ship` and `adjust` in the service, but then every cross-cutting wish (logging, metrics, auth,
  alerts) lands in the same methods. Instead, **wrap** the dispatcher. A middleware is a function
  `(next: Dispatch) => Dispatch`: it can look at the command, call `next`, look at the outcome, and add
  behaviour around it. The handlers and the service don't change at all.
  Python equivalent: a decorator around the dispatch function; Express/Koa middleware is the same shape.
- **Composition order matters.** `compose(dispatch, a, b)` builds `a(b(dispatch))`: `a` sees the
  command first and the outcome last.

## Your task (`exercise.ts`)

Parts 1-3 are in `domain.ts`, `repository.ts`, `service.ts`. The types `Command`, `CommandError`,
`Outcome`, `Dispatch`, `Middleware` are given. Implement:

1. `parseCommand(input: unknown)`. Non-objects (including arrays), an unknown `type`, a missing or
   non-string `sku`, a missing/blank `name`/`orderId`/`reason`, a non-number `qty`/`reorderLevel`, or a
   non-integer `delta` give `{ kind: "invalid-command", reason }` (your wording, except an unknown type:
   `"unknown command type: <type>"`). A string `sku` that `parseSku` rejects, or a number that
   `parseQuantity` rejects, returns that domain error.
2. `createDispatcher(service: InventoryService): Dispatch`: one service call per command type.
3. `compose(dispatch, ...middleware): Dispatch`, first middleware outermost; no middleware returns
   `dispatch` itself.
4. `lowStockAlerts(repo, notifier): Middleware`: after a **successful** `ship` or `adjust` whose new
   level is `<=` the product's `reorderLevel`, send
   `Low stock: AAA-0001 has 4 left (reorder level 5)`. Return the outcome unchanged.
5. `handle(input: unknown, dispatch)`: parse, then dispatch; parse errors are returned without dispatching.

## How this connects

- **TS 06 (parse, don't validate)** at the system edge, and **TS 07 (Result)** to chain parse errors.
- **TS 10 (strategy)** and **TS 11 (event emitter)**: other ways to add behaviour without editing the
  core. Middleware is the decorator pattern applied to a function.
- **python/20-capstone-expense-cli** put a CLI around a domain core; this is the same layering, typed
  end to end.
- **Parts 1-3**: notice that nothing in `service.ts` changed to ship this feature.
