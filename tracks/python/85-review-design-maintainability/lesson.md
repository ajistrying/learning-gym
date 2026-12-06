# Code review: design and maintainability

## The pull request

> **PRICE-58: wholesale pricing (15% off orders of 100+ units)** (author: Alex, joined two months ago)
>
> Wholesale customers get 15% off any order of 100 units or more. I made discounts pluggable (a
> strategy registry) so marketing can add promotions later, moved the DB lookups into pricing so
> callers don't have to fetch prices, and switched money to `Decimal`, which we should have used
> all along. Invoices apply the same discount.
>
> Tests: added `test_wholesale_discount`; existing suite green.

`pr.py` concatenates the three files the PR touches (banners mark each file). The interesting part
of the diff for `pricing/quote.py` against `main`:

```diff
-def quote(customer_id: str, items: list[tuple[str, int]]) -> int:
-    """Total in cents, tax included.
-
-    Called by public API v1 (POST /v1/quote, documented for partners) and the mobile app.
-    """
-    customer = customers_repo.get(customer_id)
-    prices = products_repo.prices([sku for sku, _ in items])
-    subtotal = sum(prices[sku] * qty for sku, qty in items)
-    return round(subtotal * (1 + TAX_RATE))
+def quote(customer_id: str, lines: list[tuple[str, int]], db_path: str = "/srv/shop.db") -> Decimal:
+    """Price an order for a customer: subtotal, best discount, then tax."""
+    ...
```

`customers_repo` and `products_repo` were the storage layer; `pricing/` had no database code before
this PR. `billing/invoice.py`'s `invoice_total` is new in this PR.

## How to review for design

Use the method from 81 (description first, risk-first, correctness, design, nits). Nothing here is a
security hole or a crash on the happy path; the risks are slower and more expensive:

1. **Contracts first.** Who calls the code that changed? A renamed parameter or a changed return type
   or unit on a public function is a breaking change: a **blocker** unless the PR handles migration
   (new function, deprecation, versioned endpoint). Always read the old signature, not just the new.
2. **Layering.** Does each module still do one kind of thing? Domain logic that opens connections or
   reads requests can't be tested or reused without them.
3. **Duplication that will drift.** Two copies of a business rule will disagree; look for the
   difference that already exists.
4. **Abstractions that fit the problem.** A framework for one case (speculative generality) costs
   readability now for flexibility nobody has asked for. "Duplication is far cheaper than the wrong
   abstraction" cuts both ways: here there's both.
5. **Names that tell the truth** and **tests that cover the risky parts** (boundaries, rounding, the
   paths the PR changed).

Design comments need the most care with tone: the author made choices on purpose. Name the concrete
cost ("a typo'd kwarg silently means no discount"), propose the smaller alternative, and separate
"must change" from "consider".

## Your task

Fill `REVIEW` in `exercise.py` with `Comment(line, severity, note)` entries pointing at lines of
`pr.py`. `pr.py` has **6 planted issues: 1 blocker and 5 others**. Target 25 minutes.

Grading (same for all of this module): every blocker found at severity >= its planted one; 70% of the
others; at most 6 comments on lines with no planted issue; notes of 15+ characters. Misses are
reported by vague area. After you pass, compare your notes with the reference review (`solution.py`
in the track folder; the follow-up lists every issue).

## How this connects

The refactoring reps (38-49) and legacy rescue (50-53) are the fixing side of these comments:
extract a pure function, push I/O to the edges, collapse duplication. The design principles module
(09-14) has the vocabulary (layering, coupling) to name the problem in one line. Exercise 59 (invoice
totals) is what rounding drift looks like once it ships.
