# Writing tests: stateful and model-based testing

**Why this exists.** Caches, carts, ledgers, connection pools: their output depends on *history*.
A bug that only shows up after "read, then overwrite, then read again" survives any number of
single-call tests, and it's tedious to guess which of the thousands of three-step sequences matter.
Model-based testing lets the computer explore sequences and lets a simple model judge the answers.
It is how databases, distributed systems and standard-library containers are tested in practice.

**First principles**
- **Think in sequences.** For a stateful API, a test is a story: set up a state, act, observe. The
  interesting stories cross features: read *then* evict, delete *then* refill, overwrite *when full*.
  Write a few by hand; they document intent and make failures readable.
- **A model (oracle) is a second, obviously-correct implementation**: no performance tricks, often
  built on a standard type. For an LRU cache, a plain `dict` is enough: dicts keep insertion order,
  so "make most recent" is pop + re-insert and the least recent key is `next(iter(d))`. If the model
  is as clever as the real thing, it will share its bugs.
- **Compare after every step, not just at the end.** Check return values (`get`, `delete`) and the
  observable state (`keys()`, `len`, `in`). A divergence caught at step 7 is easy to explain; one
  seen at step 200 isn't.
- **Generate sequences cheaply**: `random.Random(seed)` choosing an operation and a key per step.
  Use a *small key space* (say 0-5) and a small capacity, so keys collide, overwrite and get evicted
  constantly. Keep a log of the operations and put it in the assert message: that log is the repro.
- **Hypothesis stateful testing** does the same with less code and better failures: a
  `RuleBasedStateMachine` subclass with `@rule(...)` methods (operations, each with strategies for
  its arguments) and `@invariant()` methods (checked after every step). `TestX = Machine.TestCase`
  exposes it to pytest. On failure Hypothesis *shrinks the sequence* and prints the shortest
  program of steps that reproduces the bug.
- Example tests for recency stories + one model-based test is a strong, interview-ready suite.

## Your task (`exercise.py`)
`impl.py` (read-only) has `LRUCache(capacity)` with `get`, `put`, `delete`, `len`, `in` and
`keys()`. The class docstring is the spec. Write at least 3 tests (a `Machine.TestCase` counts)
covering:
1. eviction order, and how `get` and overwriting `put` change it;
2. what overwriting does when the cache is full;
3. `delete` followed by further operations;
4. invalid capacity;
5. a model-based test that runs many random sequences and compares against your model after every
   step (seeded `random`, a `RuleBasedStateMachine`, or both).

`gym check` runs your tests against `impl.py` and against several buggy variants, and tells you
which variants survived. Some of them only misbehave after a particular sequence of calls.

## How this connects
- **73-hypothesis-properties**: properties of single inputs; here the "input" is a whole sequence
  of operations, and shrinking minimises the sequence.
- **72-exceptions-and-properties**: the seeded-random idea again, with an operation log as the
  failure message.
- **22-kv-store-transactions** and the leveled problems (63-68): stateful APIs where a model-based
  test would have caught the cross-level bugs.
