# Code review: a performance PR

## The pull request

> **SHOP-912: "Customers also bought" on the product page** (author: Jordan, with an AI assistant)
>
> Adds `related_products(conn, sku)` for the product page, and moves the nightly ads feed export
> into the same module.
>
> - The product page calls `related_products` on **every view**: ~400 requests/s at peak, p99 budget
>   50 ms for the whole page. Results are cached per SKU.
> - `order_lines` has **80M rows** (order_id, sku) and grows ~200k/day; there are 2M products.
> - The ads partner pulls the feed once a night.
>
> "Works great locally against the dev DB (3k order lines): 4 ms per call. The cache makes repeat
> views free."

The whole of `pr.py` is new.

## How to review for performance

Use the method from 81 (description first, risk-first, correctness, design, nits). Performance
review is mostly arithmetic with the numbers in the description:

1. **Find the hot path and its multiplier.** Per request at 400/s, per row of an 80M-row table, per
   item in a loop: cost x frequency is what matters. A slow nightly job is a minor; a slow page view
   is an outage.
2. **Plug real sizes into each loop.** Nested loops over the same data are O(n x m); "4 ms on 3k rows"
   says nothing about 80M. Ask what the worst realistic input is (the most popular product), not the
   average.
3. **Where does the data live?** Pulling a whole table into Python to filter or aggregate it is
   almost always wrong; the database has indexes, joins and GROUP BY.
4. **Caches need a bound, an expiry and a key you control.** An unbounded dict is a memory leak with
   a good excuse.
5. **Small constant factors** (work repeated inside a loop that could be hoisted, sorting everything
   to take ten) are minor: worth a comment, rarely worth blocking.

Calibrate: something that takes the page down at the stated load is a **blocker**; memory that grows
until a restart is **major**; constant-factor waste is **minor**. Back each comment with a number
("50k orders x 80M lines = 4e12 comparisons").

## Your task

Fill `REVIEW` in `exercise.py` with `Comment(line, severity, note)` entries pointing at lines of
`pr.py`. `pr.py` has **7 planted issues: 2 blockers and 5 others**. Target 20 minutes.

Grading (same for all of this module): every blocker found at severity >= its planted one; 70% of the
others; at most 7 comments on lines with no planted issue; notes of 15+ characters. Misses are
reported by vague area. After you pass, compare your notes with the reference review (`solution.py`
in the track folder; the follow-up lists every issue).

## How this connects

Bug hunt 60 (sales report) and the leveled problems (63-68) put you on the other side: making code
fast enough. The SQL track is where the blockers' fix lives (JOIN + GROUP BY + an index). Exercise 81
had the same N+1 shape with an HTTP service instead of a database.
