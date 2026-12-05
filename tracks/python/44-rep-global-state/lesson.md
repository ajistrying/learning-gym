# Refactoring rep: global mutable state → pass state explicitly

**The smell.** A module-level `_settings` dict that `configure()` mutates and every other function
reads. The function signatures lie: `receipt(items)` looks like it depends only on `items`, but its
output depends on whoever last called `configure`.

**Why it hurts.**
- **Concurrency**: one process serves many stores. Request A configures euros, request B
  configures dollars, A prints its receipt in dollars. No lock fixes the design; it only hides it.
- **Tests**: every test must reset the global or it leaks into the next one, and test order
  starts to matter.
- **Reasoning**: to know what a function returns you must know the whole call history.

**The move: make the dependency a parameter**
1. Gather the global's contents into a value type: `@dataclass(frozen=True) class StoreConfig`.
   Frozen, so it can be shared between threads without anyone changing it underneath.
2. Add it as a parameter to the functions that read the global, with a default equal to today's
   initial settings, so existing callers keep working.
3. Pass it down: `receipt` hands `config.currency` to `format_money` instead of
   `format_money` reaching for the global.
4. Delete `configure()` and the global. Callers that used to configure now build a `StoreConfig`
   once (e.g. per store at startup) and pass it.

Sometimes truly ambient context (a request ID for logging) is better in a `contextvars.ContextVar`
than threaded through every call; that's the principled version of a global. Business settings
that change results, like currency and tax, should be explicit.

## Your task (`exercise.py`)
`format_money(cents)` and `receipt(items)` keep today's output with the default store ($, 0% tax), and:

1. `StoreConfig` is a frozen dataclass: `currency: str = "$"`, `tax_rate: int = 0` (percent).
2. `format_money(cents, currency="$")` and `receipt(items, config=<default StoreConfig>)`.
3. `configure` is gone; the module has no `global` statement and no module-level `dict`, `list`
   or `set` (a module-level *frozen* default config is fine).
4. **New requirement:** receipts for different stores can be produced concurrently from one
   process (the test runs 200 mixed receipts on 8 threads).

## How this connects
- **12-dependency-injection**: same move with collaborators instead of settings.
- **29-functional-core-shell**: explicit inputs are what make a core pure and testable.
- **43-rep-temporal-coupling**: `configure()` then `receipt()` was hidden temporal coupling too.
