# Enums and structural pattern matching

**Why this exists.** Many values in a program come from a small, fixed set: order states, directions,
log levels. Plain strings let `"shiped"` slip through. And the code that branches on them tends to
grow into long `if/elif` chains that check types and unpack tuples by hand.

**First principles**
- `Enum` defines a closed set of named constants. `StrEnum` members are also real strings, so
  `OrderStatus("paid")` looks a member up by value and `OrderStatus.PAID == "paid"` is true.
- `match` (Python 3.10+) does *structural* matching: it checks shape and pulls parts out at once.
  - literal / dotted-name patterns: `case OrderStatus.PAID:` or `case "quit":`
  - sequence patterns: `case ["go", direction]:`, `case ["take", *items]:`
  - class patterns: `case Circle(radius=r):` matches an instance and binds its attribute
  - alternatives and guards: `case "quit" | "exit":`, `case Rect(w=w, h=h) if w == h:`
  - `case _:` is the catch-all.
- A bare name in a pattern *captures*; it never compares. Use dotted names for constants.

**Arjan's angle:** use `match` when you are dispatching on the *shape* of data, not as a fancy
`switch`. A state machine with an enum plus a `match` on `(state, event)` reads like a transition
table, and illegal transitions fall through to one explicit error.

## Your task (`exercise.py`)
1. `OrderStatus(StrEnum)` with members `PENDING="pending"`, `PAID="paid"`, `SHIPPED="shipped"`,
   `CANCELLED="cancelled"`.
2. `next_status(status: OrderStatus, event: str) -> OrderStatus` using `match (status, event)`:
   PENDING+"pay" -> PAID, PAID+"ship" -> SHIPPED, PENDING or PAID + "cancel" -> CANCELLED.
   Anything else raises `ValueError`.
3. `area(shape) -> float` for the given `Circle(radius)` and `Rect(w, h)` dataclasses using class
   patterns (circle: `math.pi * r * r`). Unknown shapes raise `TypeError`.
4. `parse_command(text: str) -> tuple` matching on `text.split()`:
   `"go north"` -> `("move", "north")`; `"quit"` or `"exit"` -> `("quit",)`;
   `"take a b"` -> `("take", ["a", "b"])` (at least one item); anything else -> `("unknown",)`.
