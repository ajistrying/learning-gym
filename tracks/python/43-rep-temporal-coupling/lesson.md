# Refactoring rep: temporal coupling → make the invalid order impossible

**The smell.** A class whose methods only work when called in a particular sequence:
`load_timesheets()`, then `set_rates()`, then `tally()`, then `payslips()`. Nothing in the API says
so. Skip `tally()` and `payslips()` returns `{}`: no exception, just nobody paid.

**Why it hurts.** The correct order is knowledge that lives outside the code, in one caller and in
people's memory. Every new caller is a chance to get it wrong, and the failure is *silent*. The
object also spends part of its life half-built (rates set, hours not tallied), and every method
has to cope with that.

**The move: require what you need at construction, compute the rest**
1. Find the steps that only *provide inputs* (`load_timesheets`, `set_rates`). Turn them into
   constructor parameters: an object that can't be created without its inputs can't be used
   without them.
2. Find the steps that *derive state* (`tally`). Do them inside the constructor, or lazily inside
   the method that needs them, never as a public step.
3. Validate the inputs in the constructor while you're there: the object is either complete and
   valid, or it doesn't exist.
4. Keep internal state private (`_hours`) and take your own copies of mutable inputs, so a caller
   mutating its list afterwards can't change a run that already exists.
5. Fix the callers (`run_payroll` becomes one line).

Other shapes of the same fix: a builder whose `build()` is the only way to get the object, a
function that takes everything (`compute_payslips(entries, rates)`), or a context manager when the
coupling is open/close.

## Your task (`exercise.py`)
`run_payroll(entries, rates)` keeps returning the same payslips, and:

1. `PayrollRun(entries, rates)`: the constructor takes exactly those two parameters (calling
   `PayrollRun()` is a `TypeError`).
2. `payslips()` is the only public method (no `load_timesheets`, `set_rates`, `tally`; private
   helpers starting with `_` are fine). It can be called any number of times with the same result.
3. A run is unaffected by later mutation of the `entries` list or `rates` dict it was built from.
4. **New rule:** if any employee in `entries` has no rate, the constructor raises `ValueError`
   whose message names the employee.

## How this connects
- **05-context-managers**: the open → use → close version of temporal coupling, solved with `with`.
- **41-rep-data-clumps**: same idea at value level: `__post_init__` means an invalid `Booking`
  never exists.
- **44-rep-global-state**: hidden mutable state is the other half of "works only if you call
  things in the right order".
