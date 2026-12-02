# Dependency injection: pass collaborators in

**Why this exists.** A class that creates its own collaborators (`SmtpMailer()`, `datetime.now()`,
`open("users.db")`) is welded to them. To test it you need a mail server and a fixed clock; to change
the mailer you edit the class. Dependency injection is the boring fix: **pass collaborators in**.

**First principles**
- A *dependency* is anything your code uses but does not own: storage, network, clock, randomness.
- *Injection* just means receiving it as a parameter (usually in `__init__`) instead of
  constructing or importing it inside. No framework needed.
- Type the parameter with a **Protocol** describing only what you use. Then production passes the
  real thing and tests pass a **fake**: a tiny in-memory class implementing the same protocol.
- Time is a dependency too. Accept `clock: Callable[[], datetime]` and default it to
  `datetime.now` so callers are not burdened.
- Wire the real objects together in one place (the "composition root", e.g. `main()`).

**Arjan's angle:** this is the core move that makes everything testable and changeable. Combined
with Protocols it gives you the "D" in SOLID (dependency inversion): high-level code depends on an
abstraction it owns, not on the low-level details.

## Your task (`exercise.py`)
Refactor `SignupService`:
1. Define `Mailer(Protocol)` with `send(self, to: str, subject: str, body: str) -> None`.
2. `SignupService(mailer: Mailer, clock: Callable[[], datetime] = datetime.now)`. Keep
   `SmtpMailer` as the real implementation, but the service must not create it.
3. `signup(email: str) -> datetime`: normalise the email (strip + lowercase). Raise `ValueError` if
   it has no `@` or is already registered. Store it in `self.users: dict[str, datetime]` with the
   clock's time, send one mail with subject `"Welcome"` and body
   `f"Welcome {email}, you joined on {joined:%Y-%m-%d}."`, and return the join time.
4. If the mailer raises, the user must **not** stay registered (and the error propagates).
