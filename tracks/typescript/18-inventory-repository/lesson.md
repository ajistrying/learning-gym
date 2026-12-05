# Inventory service, part 2: the repository

**The problem.** The service layer (part 3) needs to load products and events and store new ones.
If it talks to a database client directly, every test needs a database and every storage decision
leaks into business logic. The **repository** pattern puts a small interface between them: a
collection-like API in *domain* terms (`findProduct(sku)`, `append(event)`), behind which any storage
can sit.

**First principles**

- **The interface is a port; the class is an adapter.** `InventoryRepository` belongs to the
  application and says what *it* needs. `InMemoryInventoryRepository` is one adapter; a Postgres one
  would be another. Business code depends only on the interface.
- **Structural typing makes this cheap.** In Python you'd write a `Protocol`. In TypeScript any object
  with the right methods *is* an `InventoryRepository`, class or not, so tests can pass a five-line
  object literal. `implements` is optional; it just moves the error to the class declaration.
- **Async from day one.** Real storage is I/O, so the interface returns promises even though the
  in-memory version could be synchronous. Changing a sync interface to async later touches every caller.
- **Copy at the boundary.** A database hands you fresh objects; an in-memory map hands you *the*
  object. Copy on save and on read, or a caller mutating a result will silently corrupt the store,
  and tests against the fake will pass where production would fail.
- **Contract tests.** The test file defines `repositoryContract(name, make)`, a suite any
  implementation must pass. That's how you keep the in-memory fake honest.

## Your task (`exercise.ts`)

`domain.ts` is part 1, finished. In `exercise.ts`:

1. Declare `interface InventoryRepository` with:
   - `saveProduct(product: Product): Promise<void>` (insert, or replace the one with the same SKU)
   - `findProduct(sku: Sku): Promise<Product | undefined>`
   - `listProducts(): Promise<Product[]>` (sorted by SKU)
   - `append(event: StockEvent): Promise<void>`
   - `eventsFor(sku: Sku): Promise<StockEvent[]>` (that SKU's events, oldest first)
2. Implement `InMemoryInventoryRepository`. Use `#private` fields. Nothing a caller does to an
   object passed in or handed out may change what's stored.
3. `currentStock(repo: InventoryRepository, sku: Sku): Promise<Result<Quantity, DomainError>>`, using
   `stockLevel` from the domain.

## How this connects

- **python/18-repository**: the same pattern with a `Protocol`; compare how little ceremony the
  structural interface needs here.
- **TS 09 (structural DI)**: the repository is the first injected dependency of the project.
- **Part 1 (`domain.ts`)**: branded `Sku` keys and the `StockEvent` union mean the repository can't
  be handed a raw string or a malformed event.
