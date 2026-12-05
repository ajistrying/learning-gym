# Domain events + unit of work

**Why this exists.** A transfer touches two accounts, and something must happen afterwards
("email Alice that her balance is low"). The naive version does it all inline: update a dict,
update another, send the email. Then the second update fails, and Alice has lost money *and* got
an email about it. Two questions every backend job eventually asks: **how do I make several changes
all-or-nothing**, and **how do I trigger side effects without welding them into the domain?**

**First principles**
- **Aggregate**: a domain object that guards its own rules (`Account.withdraw` refuses to
  overdraw). It knows nothing about storage or email.
- **Domain events** are facts in the past tense, recorded by the aggregate as plain values:
  `Withdrawn("alice", 4500)`, `LowBalance("alice", 500)`. The aggregate *records* them; it does
  not *act* on them. That keeps the domain pure and testable.
- **Unit of work (UoW)**: one object representing one atomic operation. Inside `with uow:` you load
  and change aggregates; nothing is persisted until `uow.commit()`. Leaving the block without
  commit (or with an exception) rolls back. With a real database this wraps a transaction; here the
  "database" is a dict, so rollback simply means *never writing*.
- The **repository** loads aggregates and remembers which ones it handed out (`seen`). That's how
  the UoW knows what to save and where to collect events from.
- **Message bus**: a dict `{EventType: [handlers]}`. After a successful commit, the service drains
  the events and hands each to the bus. Failed transfer: no commit, no events, no email.
- New reaction to an event (an audit log, a push notification) = register a new handler. The
  domain and the transfer service don't change.

**Arjan's angle:** this is the observer pattern made safe: events are data, and when they are
dispatched is a deliberate decision (after commit), not a side effect hidden inside a setter.

## Your task (`exercise.py`)
Amounts are `int` cents. The event dataclasses are given.

1. `Account(id: str, balance: int = 0)` with `balance`, `events: list`, and:
   - `deposit(amount)`: adds, records `Deposited(id, amount)`.
   - `withdraw(amount)`: raises `InsufficientFunds` (changing nothing) if `amount > balance`;
     else subtracts, records `Withdrawn(id, amount)`, and then `LowBalance(id, new_balance)` if the
     new balance is **strictly** below `Account.LOW_BALANCE` (1000).
2. `AccountRepository(balances: dict[str, int])`: `get(account_id) -> Account` builds an `Account`
   from the stored balance (unknown id raises `KeyError`) and returns **the same object** on
   repeated calls; keeps loaded accounts in `seen`.
3. `UnitOfWork(balances: dict[str, int])`: the dict is the database.
   - `with uow:` gives a fresh `uow.accounts` repository; `__exit__` calls `rollback()`.
   - `commit()` writes the balance of every loaded account back into the dict. Nothing else ever
     writes to it.
   - `collect_new_events()` yields every event recorded by loaded accounts, in load order, and
     removes them (a second call yields nothing). It must still work **after** the `with` block.
   - A `UnitOfWork` can be used for several `with` blocks in a row.
4. `MessageBus(handlers: dict[type, list[Callable]])`: `handle(event)` calls each handler registered
   for `type(event)`, in order; events with no handlers are ignored.
5. `transfer(uow, bus, source, target, amount) -> None`: `ValueError` if `amount <= 0` or
   `source == target`. Inside one `with uow:` withdraw from source, deposit to target, commit.
   Only then publish the collected events through the bus. Any error propagates with nothing
   persisted and nothing published.

## How this connects
- **14-observer**: the bus is an observer registry, but events are values and dispatch happens at
  a moment you choose.
- **05-context-managers**: the UoW *is* a context manager; `__exit__` is the rollback guarantee.
- **18-repository** and **31-ports-and-adapters**: the repository is a port; the dict-backed UoW
  is the in-memory adapter you'd swap for a SQL one.
- **22-kv-store-transactions**: commit/rollback semantics again, now driving a domain model.
