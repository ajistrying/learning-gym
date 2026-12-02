# Decorators: wrap behaviour without touching it

**Why this exists.** Logging, timing, retries, caching and access checks are *cross-cutting*: they
apply to many functions but are not what any of those functions is about. Copy-pasting them into
every body buries the real logic. A decorator adds the behaviour once, from the outside.

**First principles**
- Functions are objects. A decorator is just a function that takes a function and returns a new
  one: `@deco` above `def f` means `f = deco(f)`.
- The returned `wrapper(*args, **kwargs)` closes over the original and calls it, adding behaviour
  before/after.
- `@functools.wraps(func)` copies `__name__`, `__doc__` and friends onto the wrapper and sets
  `__wrapped__`. Without it, tracebacks, docs and introspection all say "wrapper".
- A decorator with arguments is a **factory**: `@retry(times=3)` calls `retry(times=3)` first, which
  returns the actual decorator. That is three levels of nested functions.
- State can live on the wrapper itself (`wrapper.calls = 0`) or in the closure.
- Optional, for type checkers: `def deco[**P, R](func: Callable[P, R]) -> Callable[P, R]` keeps the
  wrapped function's parameter and return types (`**P` is a ParamSpec). The tests don't require it.

**Arjan's angle:** decorators are great for genuinely cross-cutting concerns, but they hide control
flow. Keep them small, preserve metadata, and inject their dependencies (clock, sleep, logger) so
they are testable.

## Your task (`exercise.py`)
1. `count_calls(func)`: the wrapper exposes `wrapper.calls`, the number of times it was called.
   Preserve the name and docstring.
2. `retry(times: int, exceptions: tuple[type[BaseException], ...] = (Exception,), delay: float = 0,
   sleep: Callable[[float], None] = time.sleep)`: call the function up to `times` attempts. If it
   raises one of `exceptions`, call `sleep(delay)` and try again (no sleep after the final attempt).
   After the last failure, re-raise that exception. Other exceptions propagate immediately.
   `times < 1` raises `ValueError` when `retry(...)` is called.
3. `timed(report: Callable[[str, float], None], clock: Callable[[], float] = time.perf_counter)`:
   after each call (even if it raises) call `report(func.__name__, elapsed)`. Return the result.
