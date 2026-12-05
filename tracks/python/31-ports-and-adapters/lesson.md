# Ports and adapters (hexagonal architecture)

**Why this exists.** In the legacy `sign_up`, the rule "emails are unique" is written in SQL, the
welcome message is a `print`, and ids come from `uuid`. Want Postgres? Edit the rules. Want real
email? Edit the rules. Want a fast test? Spin up a database. The business logic has no home of
its own.

**First principles**
- Draw a line around the **core**: domain types (`User`) and use cases (`SignUp`). The core
  states what it *needs* from the outside as small interfaces called **ports**
  (`UserRepository`, `Notifier`). The core owns these interfaces.
- **Adapters** implement ports with real technology: `SqliteUserRepository`, `ConsoleNotifier`
  (later `SmtpNotifier`, `PostgresUserRepository`). They live *outside* the core.
- **The dependency rule**: source code dependencies point inwards. Adapters import the core; the
  core never imports an adapter, SQL, or `print`.
- Something has to plug adapters into ports: the **composition root** (your `main()` or app
  factory) builds `SignUp(SqliteUserRepository(conn), SmtpNotifier(...))`.
- Tests plug in **fakes** (`InMemoryUserRepository`, a list-collecting notifier) and run in
  microseconds.
- How do you know the fake behaves like the real thing? A **contract test**: one test suite,
  parametrized over every adapter of a port. If the in-memory repo passes the same tests as the
  SQLite one, tests against the fake mean something.

**Arjan's angle:** this is dependency injection + Protocols applied at the scale of a whole
service. He stresses that the core shouldn't know which database or email provider exists; this is
the architecture that enforces it.

## Your task (`exercise.py`)
**Core**
1. `User`: frozen dataclass `id: str, email: str, name: str`.
2. `EmailTaken(ValueError)`.
3. Ports (`typing.Protocol`): `UserRepository` with `get_by_email(email: str) -> User | None` and
   `add(user: User) -> None`; `Notifier` with `send(to: str, message: str) -> None`.
4. `SignUp(users, notifier, new_id: Callable[[], str] = <uuid4 hex>)`, called as
   `sign_up(email, name) -> User`:
   - normalise email (strip + lowercase); `ValueError` if it has no `@` or `name` is blank;
   - `EmailTaken` if the repository already has that email;
   - otherwise create `User(new_id(), email, name)`, `add` it, send `"Welcome, {name}!"` to the
     email, and return the user.
   - `SignUp`'s source must not mention SQLite, `print`, or any concrete adapter.

**Adapters**
5. `InMemoryUserRepository()`.
6. `SqliteUserRepository(conn: sqlite3.Connection)`: creates its table if missing; data written
   through one instance is visible to another on the same connection; commits its writes.
7. `ConsoleNotifier`: prints `to {to}: {message}`.

## How this connects
- **12-dependency-injection**: `SignUp` receives its collaborators; nothing is constructed inside.
- **10-protocols**: ports are Protocols, so adapters need no inheritance.
- **18-repository**: the repository you built there is exactly a port with adapters.
- **29-functional-core-shell**: same direction of thought; the adapters are the shell, grown up.
- **32-domain-events-uow** (next) adds transactions and side effects that happen *after* commit.
