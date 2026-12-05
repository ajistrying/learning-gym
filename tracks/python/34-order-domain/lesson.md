# Order pipeline, part 1: a domain model you can trust

**Why this exists.** This project builds the core of a shop's checkout over four parts: domain
model, pricing rules, service layer, and finally a legacy refactor. Every later part stands on the
objects you write here, so they must make bad data impossible rather than hoping callers behave.
Job exercises often start like this ("model an order with line items and a status"), and the
grader looks at how you model, not only whether totals come out right.

**First principles**
- **Value objects** are defined by their values: two `Money("10")` are the same money. Make them
  frozen dataclasses, validate in `__post_init__`, and return *new* values from operations.
- **Entities** have an identity that survives change: an order stays order `o1` while lines are
  added. Compare them by id (`@dataclass(eq=False)` plus your own `__eq__`/`__hash__`).
- **Money is `Decimal` + currency.** Floats can't hold 0.10 exactly. Normalise every amount to
  whole cents with `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`, refuse floats outright
  (`Decimal(0.1)` is 0.1000000000000000055...), and refuse to add euros to dollars.
- **Operator overloading** makes money read like maths: `price * 3`, `a + b`, `a < b`. Return
  `NotImplemented` for operand types you don't support; Python then raises `TypeError` for you.
  `functools.total_ordering` fills in `<=`, `>`, `>=` from `__lt__` and `__eq__`.
- **A status is an `Enum`, and transitions are data.** A dict `{status: allowed next statuses}`
  plus one `_move()` method beats `if` checks scattered over every method.
- **Exceptions say what went wrong in domain terms**: `InvalidTransition` reads better in a log
  than a bare `ValueError`, and callers can catch the whole family via `OrderError`.

**Arjan's angle:** model the domain first with dataclasses and enums, keep it free of I/O, and
push validation into the objects so the rest of the code never re-checks the same thing.

## Your task (`exercise.py`)
The exception classes are given: `OrderError`, `InvalidTransition(OrderError)`,
`CurrencyMismatch(ValueError)`.

1. `Money`: frozen dataclass `amount: Decimal`, `currency: str = "EUR"`.
   - Accepts `Decimal`, `int` or `str` amounts and stores a `Decimal` rounded half up to cents.
     A `float` -> `TypeError`; non-numbers, NaN or infinity -> `ValueError` (catch
     `InvalidOperation`). Currency must be 3 uppercase letters, else `ValueError`.
   - `Money.zero(currency="EUR")`; `+` and `-` with another `Money`; `*` by an `int` or
     `Decimal` from either side (not `bool`, not `float`); `<` (and so `<=`, `>`, `>=`).
     Mixing currencies in `+`, `-` or comparisons -> `CurrencyMismatch`.
   - `str(Money("3.5", "USD")) == "3.50 USD"`. Negative money is allowed (it is a value, not a
     price).
2. `LineItem`: frozen dataclass `sku: str`, `unit_price: Money`, `quantity: int = 1`. The sku is
   stripped and upper-cased; blank sku, a price `<= 0`, or a quantity that isn't an `int >= 1`
   (`True` doesn't count) -> `ValueError`. Property `total -> Money`.
3. `OrderStatus(Enum)`: `PENDING`, `PAID`, `SHIPPED`, `CANCELLED`. Allowed moves:
   pending -> paid or cancelled, paid -> shipped. Shipped and cancelled are final.
4. `Order`: dataclass `id: str`, `customer_id: str`, `currency: str = "EUR"`,
   `lines: tuple[LineItem, ...] = ()`, `status: OrderStatus = OrderStatus.PENDING`.
   - Blank `id` or `customer_id` -> `ValueError`. Equal (and hashed) by `id` only.
   - `add_line(sku, unit_price, quantity=1)`: only while pending (else `OrderError`); currency
     must match the order's (`CurrencyMismatch`). Adding a sku that is already there merges the
     quantity, keeping the line's position; a different price for it -> `ValueError`.
   - `remove_line(sku)`: only while pending; unknown sku -> `KeyError`.
   - `line_for(sku) -> LineItem | None` (sku matched like `LineItem` normalises it).
   - `subtotal -> Money` (zero in the order's currency when empty).
   - `mark_paid()` (an empty order -> `OrderError`), `ship()`, `cancel()`. A move that isn't
     allowed -> `InvalidTransition`.

## How this connects
- **01-dataclasses**: frozen value objects, `__post_init__` validation, `dataclasses.replace`.
- **03-enums-match**: the status enum and an explicit transition table.
- **06-exceptions**: a small domain exception hierarchy.
- **16-kata-primitive-obsession**: `Money` and `LineItem` instead of loose floats and strings.
- **19-expense-domain**: same "pure domain core" idea, now with `Decimal` and currencies instead
  of integer cents.
