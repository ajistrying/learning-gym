# Order pipeline, part 3: a service layer with ports and events

**Why this exists.** You now have a solid domain (part 1) and pricing (part 2). Something has to
run a use case end to end: load the order, price it, charge the card, record the result, tell the
rest of the system. If that orchestration leaks into a web handler or into `Order` itself, you get
code that needs a real database and a real payment provider just to be tested. The **service
layer** is the one place that orchestrates, and it talks to the outside world only through
**ports** (Protocols) that tests replace with fakes.

**First principles**
- **One method per use case**: `place_order`, `checkout`, `cancel`. Each loads what it needs,
  asks the domain to do the work, saves, then announces what happened. Rules stay in the domain;
  the service only sequences.
- **Ports are Protocols owned by the core.** `OrderRepository` and `PaymentGateway` describe what
  the service needs, not what Stripe or Postgres offer. Adapters (real or fake) implement them.
  The clock and id generator are ports too, injected as plain callables.
- **A fake repository should behave like storage.** If it hands out the same object it stored,
  a service that forgets to `save()` still passes its tests. Store and return copies.
- **Check before side effects.** Charging a card can't be undone by an exception. Verify the
  order is still pending *before* calling the gateway, and pass an **idempotency key** (the order
  id) so a retried request can't charge twice at the provider either.
- **Domain events** are small frozen dataclasses named in the past tense (`OrderPaid`). The
  service publishes them *after* saving, so a subscriber that reads the repository sees the new
  state. Emails, analytics and stock updates subscribe; the service never imports them.
- **Errors: exceptions or results?** Here a declined card raises `PaymentDeclined` (after
  publishing `PaymentFailed`), and domain problems raise `OrderError` subclasses. A `Result`
  return type is a valid alternative; what matters is that failures are explicit, typed, and
  leave the system consistent (the order stays pending, so the customer can retry).

**Arjan's angle:** dependency injection plus Protocols is what makes a service testable with no
mocking library at all: hand-written fakes that record what happened are clearer than mocks.

## Your task (`exercise.py`)
`domain.py` and `pricing.py` (parts 1 and 2) are in your folder. `OrderNotFound(OrderError)` and
`PaymentDeclined(Exception)` are given.

1. Events (frozen dataclasses): `OrderPlaced(order_id, customer_id, total: Money, at: datetime)`,
   `OrderPaid(order_id, payment_id, amount: Money, at)`, `PaymentFailed(order_id, reason: str, at)`.
2. `EventBus`: `subscribe(event_type, handler)` and `publish(event)`, which calls the handlers
   registered for `type(event)` in subscription order (none registered: do nothing).
3. Ports: `OrderRepository(Protocol)` with `save(order) -> None` and `get(order_id) -> Order`;
   `PaymentGateway(Protocol)` with `charge(customer_id, amount, idempotency_key) -> str`
   (returns a payment id, raises `PaymentDeclined`).
4. `InMemoryOrderRepository`: stores and returns **deep copies**; unknown id -> `OrderNotFound`.
5. `Receipt`: frozen dataclass `order_id`, `payment_id`, `quote: Quote`, `paid_at: datetime`.
6. `OrderService(repo, payments, pricing, bus, clock=<now in UTC>, new_id=<uuid4 hex>)`:
   - `place_order(customer_id, lines: Iterable[tuple[sku, Money, quantity]]) -> Order`: build a
     new `Order` with id `new_id()`, add the lines; no lines -> `ValueError`. Save it, then publish
     `OrderPlaced` with the *quoted* total and `clock()`. Invalid input saves and publishes nothing.
   - `checkout(order_id) -> Receipt`: load (`OrderNotFound` propagates); not pending ->
     `InvalidTransition` **without charging**; quote; charge `quote.total` with
     `idempotency_key=order.id`. On `PaymentDeclined`: publish `PaymentFailed(order_id, str(err),
     clock())` and re-raise, leaving the order pending. On success: `mark_paid`, save, build the
     receipt with `paid_at=clock()`, publish `OrderPaid` with the same time, return the receipt.
   - `cancel(order_id) -> Order`: cancel, save, return it.
   - Call `clock()` exactly once per published event / receipt (the tests' clock ticks a minute
     per call).

## How this connects
- **12-dependency-injection**: every collaborator (repo, gateway, pricing, bus, clock, ids) is
  passed in; the service builds none of them.
- **10-protocols**: ports describe what the service needs; fakes satisfy them structurally.
- **18-repository**: persistence behind a collection-like interface, with an in-memory version.
- **14-observer**: the event bus, now keyed by event *type* with dataclass payloads.
- **06-exceptions**: typed failures, re-raised after recording them.
- **34-order-domain** and **35-pricing-rules**: the service only sequences them.
