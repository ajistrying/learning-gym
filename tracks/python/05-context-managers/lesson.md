# Context managers: guaranteed setup and teardown

**Why this exists.** Resources need pairing: open/close, lock/unlock, begin/commit-or-rollback,
patch/restore. Doing the second half by hand means it gets skipped the first time something raises.
`with` makes the pairing structural.

**First principles**
- `with cm as x:` calls `cm.__enter__()` (its return value becomes `x`), runs the body, then *always*
  calls `cm.__exit__(exc_type, exc, tb)`. Those three are `None` when the body succeeded.
- `__exit__` returning a truthy value **suppresses** the exception. Return `None`/`False` unless
  swallowing is the whole point.
- `contextlib.contextmanager` turns a generator into a context manager: code before `yield` is
  setup, the yielded value is `x`, code after is teardown. Wrap the `yield` in `try/finally`, or
  cleanup is skipped when the body raises.
- Use a class when the manager carries state you want to inspect afterwards; use the decorator
  for simple setup/teardown pairs.

**Arjan's angle:** context managers are how you make "the right thing" the default. Also notice the
`clock` parameter below: injecting time instead of calling `time.perf_counter()` directly makes
the timer deterministic to test. You will see this move again in the dependency-injection lesson.

## Your task (`exercise.py`)
1. `class Timer`: `Timer(clock=time.perf_counter)`. On enter, read the clock; on exit, set
   `self.elapsed` to the difference. `__enter__` returns the timer. `elapsed` is `None` before the
   block finishes. Never suppress exceptions (elapsed is still recorded).
2. `temp_attr(obj, name, value)` using `@contextmanager`: set `obj.name = value` for the duration of
   the block and restore the old value afterwards, even if the block raises. If the attribute did
   not exist before, delete it afterwards.
3. `class Transaction`: `Transaction(store: dict)`. `__enter__` returns a working *copy* of the
   store. On a clean exit, the store is updated to equal the copy (including deletions). If the
   block raises, the store is left untouched and the exception propagates.
