# Inventory service, part 3: the service layer

**The problem.** The draft `InventoryService` in `exercise.ts` works, but look at what it reaches
for: `new InMemoryInventoryRepository()`, `new Date()`, `randomUUID()`, `console.log`, `throw`.
Every one is a hidden dependency. You can't assert on the event timestamps or ids, can't check the
notification without capturing stdout, can't swap storage, and the signature
`ship(...): Promise<Quantity>` hides that shipping can fail.

**First principles**

- **Ports in, not built in.** Anything that touches the outside world (time, randomness, storage,
  messaging) becomes a small interface the service *receives*: `Clock`, `IdGenerator`, `Notifier`,
  plus the repository from part 2. Production passes real adapters; tests pass five-line fakes and
  get fully deterministic runs. No mocking library needed: a fake is any object with the right shape.
- **One constructor argument, an object of deps.** `new InventoryService({ repo, clock, ids, notifier })`
  reads clearly and adding a port later doesn't reorder parameters. (Constructor parameter
  properties are off in this gym, so assign to a `#deps` field yourself.)
- **Errors in the signature.** `Promise<Result<Quantity, ServiceError>>` tells callers exactly what
  can go wrong: domain errors from part 1 plus the service's own (`unknown-product`,
  `duplicate-product`). Since `ServiceError` is a union of `kind`s, callers switch on it like any
  other union.
- **The service orchestrates, the domain decides.** The service loads state, asks `applyEvent`
  whether the change is legal, and only then appends the event and sends notifications. Nothing is
  written when the domain says no.

## Your task (`exercise.ts`)

`domain.ts` and `repository.ts` are parts 1 and 2, finished. Export:

- `interface Clock { now(): Date }`, `interface IdGenerator { next(): string }`,
  `interface Notifier { notify(message: string): Promise<void> }`
- `type Deps = { repo: InventoryRepository; clock: Clock; ids: IdGenerator; notifier: Notifier }`
- `type ServiceError = DomainError | { kind: "unknown-product"; sku: Sku } | { kind: "duplicate-product"; sku: Sku }`
- `class InventoryService` with `constructor(deps: Deps)` and, all returning `Promise<Result<..., ServiceError>>`:
  - `registerProduct(product: Product)` -> the product; `duplicate-product` if the SKU exists
  - `stock(sku)` -> units on hand
  - `receive(sku, qty)`, `ship(sku, qty, orderId)`, `adjust(sku, delta, reason)` -> the new level.
    Each records one event stamped with `ids.next()` and `clock.now()`. `ship` then sends
    `Shipped 3 x AAA-0001 for order o-1` (only on success).
  - Unregistered SKUs fail with `unknown-product`; a rejected change records nothing.

No `new Date()`, `randomUUID()`, `console` or `throw` for expected failures in the service.

## How this connects

- **TS 09 (structural DI)** and **python/12-dependency-injection**: the same idea, now with four ports.
- **TS 07 (Result)**: `Promise<Result<T, E>>` is the async form.
- **TS 15**: `async/await` throughout; a rejected promise is reserved for real bugs and outages.
- **Part 4** puts a command router in front of this service and adds a feature without touching it.
