# Writing tests: fixture architecture and contract tests

**Why this exists.** Real test suites outgrow "one fixture per test". You need a database that is
expensive to set up but must look empty to every test, objects with sensible defaults that each
test tweaks, and the confidence that your fast in-memory fake behaves like the real adapter. These
are the fixture patterns you meet in every serious Python codebase, and a favourite interview
discussion ("how do you keep DB tests fast and isolated?").

**First principles**
- **Scope** decides how often a fixture runs: `function` (default, per test), `module`,
  `session`. Widen the scope of what is *expensive and read-only*; keep anything a test mutates
  function-scoped. A function-scoped fixture may use a session-scoped one, never the reverse.
- **Isolation by rollback**: share one connection for the whole session, but let each test run in
  a transaction that a function-scoped `yield` fixture rolls back afterwards. Fast and clean.
  This only works because the repository never commits: the caller owns the transaction.
- **Factory fixtures** return a function instead of an object: `make_user(name="Al")` fills in
  unique defaults for everything else. Tests state only what matters to them, and the defaults
  live in one place.
- **Parametrized fixtures** (`@pytest.fixture(params=[...])`, read `request.param`) run every
  test that uses them once per param. `request.getfixturevalue("name")` pulls in another fixture
  lazily, so the SQLite setup only happens for the SQLite run.
- A **contract test** is one suite run against every implementation of an interface. If the
  in-memory fake passes the same tests as the SQLite adapter, other tests that use the fake are
  trustworthy. These are also small **integration tests**: they hit a real (in-memory) database.

## Your task (`exercise.py`)
`impl.py` (read-only) has `InMemoryUserRepo` and `SqliteUserRepo` plus `create_schema`. The module
docstring is the contract. Build the fixtures described in the stub, then write at least 6 tests,
each requesting `repo` so it runs against both implementations, covering:
1. what `add` returns and stores (ids, email normalisation), and reading it back with `get`;
2. lookups that miss, by id and by email;
3. finding by email with a differently formatted query;
4. duplicate emails;
5. deactivation: what is stored afterwards, and an unknown id;
6. listing active users, including their order.

`gym check` runs your suite against `impl.py` and against variants where *one* implementation has
a bug, and also checks the fixture architecture (a widened scope, a parametrized fixture, a
`make_user` factory).

## How this connects
- **18-repository**: the pattern under test. A repository is an interface with swappable storage.
- **31-ports-and-adapters**: contract tests are how you prove a fake adapter honours the port.
- **70-fixtures-tmp-path**: function-scoped fixtures and `yield` teardown, now with scopes.
- **71-fakes-vs-mocks**: the fake you trusted there is exactly what a contract test justifies.
