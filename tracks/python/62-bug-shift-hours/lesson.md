# Bug hunt: night shift paid wrong twice a year

## The bug report
> **PAY-143 (P1): night-shift workers underpaid in March, overpaid in November; reminder job crashing**
>
> Shifts are entered in the site's local time and stored as aware datetimes (`zoneinfo`).
>
> - Ana worked 22:00 Saturday to 06:00 Sunday on the night US clocks sprang forward. She was on site for
>   **7** real hours; the payslip says **8.00h**. On the November night the clocks fall back, the same
>   shift is really **9** hours and we paid 8. Sites in Tokyo (no DST) are always right.
> - Weekly overtime is wrong for those weeks for the same reason.
> - The new "upcoming shifts" reminder job crashes on every run with
>   `TypeError: can't compare offset-naive and offset-aware datetimes`. The unit tests for `is_upcoming`
>   pass, because they pass `now=` explicitly.
>
> **Repro:**
> ```python
> from exercise import make_shift, hours_worked, is_upcoming
> s = make_shift("ana", "America/New_York", "2026-03-07T22:00", "2026-03-08T06:00")
> hours_worked(s)   # expected 7.0
> is_upcoming(s)    # expected False (it's in the past), currently TypeError
> ```
>
> **Expected:** `hours_worked` returns real elapsed hours, whatever the clocks did in between.
> `is_upcoming(shift)` works without an explicit `now`.

## Your task
Fix `exercise.py` so `test_exercise.py` passes. Keep the fix small: the storage format (aware,
site-local datetimes) and the public API stay as they are. Two tests already pass; keep them passing.

Interview angle: both datetimes in the subtraction are aware and correct, yet the result is wrong. Be
ready to explain exactly what Python does when it subtracts two datetimes that share a `tzinfo`.
