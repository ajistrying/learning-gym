# Bug hunt: invoices a cent off

## The bug report
> **BILL-88 (P2): invoice totals disagree with finance's spreadsheet by a cent**
>
> Finance reconciles every invoice against their own spreadsheet, which rounds each amount to the cent,
> half up. Since we launched metered SMS pricing (unit price `"0.145"`), a few percent of invoices are
> off by exactly one cent.
>
> - 3 SMS at 0.145: we bill **0.43**, finance expects **0.44** (0.435 rounded half up).
> - A single 1.25 widget: we charge **0.12** tax at 10%, finance expects **0.13** (0.125 rounded half up).
>   Other prices look fine, which is why nobody noticed in QA.
> - Group orders: when a 10.00 bill is split between 3 people we charge 3.33 + 3.33 + 3.33 = 9.99.
>   We lose the leftover cent(s) on every uneven split. The docstring promises the shares add up.
>
> **Repro:**
> ```python
> from decimal import Decimal
> from exercise import Line, line_total, invoice_totals, split_evenly
> line_total(Line("sms", "0.145", 3))              # expected Decimal('0.44')
> invoice_totals([Line("widget", "1.25", 1)]).tax  # expected Decimal('0.13')
> split_evenly(Decimal("10.00"), 3)                # expected 3.34, 3.33, 3.33
> ```
>
> **Expected:** every amount is a `Decimal` rounded to the cent **half up**, line totals included;
> split shares differ by at most a cent and always add up to the total.

## Your task
Fix `exercise.py` so `test_exercise.py` passes. Small, targeted fixes; keep the public API (a test checks
the signatures). Two tests already pass; keep them passing.

Before you fix each symptom, show the bad intermediate value in a REPL. Being able to point at the
exact number where the money goes wrong is the skill being practised.
