# Bug hunt: the empty sales dashboard

## The bug report
> **OPS-301 (P2): dashboard shows 5 orders but $0 revenue, and the order table skips rows**
>
> The ops dashboard is fed by `build_report(nightly_csv)`. Since the parser was changed to stream the
> export ("so big exports stay cheap"), the numbers are nonsense:
>
> - The headline says **5 orders**, but **total revenue 0**, an empty region breakdown and **0 pages**.
> - It only happens with real exports. A unit test that builds `SalesReport([...])` from a list shows the
>   right revenue, which is why CI stayed green.
> - Independently, even with a list: page 1 of the order table starts at the *third* order, and with
>   5 orders and 2 per page the pager shows 2 pages, so the last order can never be reached.
>
> **Repro:**
> ```python
> from exercise import build_report
> csv_text = "order_id,region,amount_cents,status\nA1,eu,1000,completed\nA2,us,2500,completed\n"
> r = build_report(csv_text, page_size=1)
> r.order_count(), r.total_cents()   # expected (2, 3500)
> r.page(1)                          # expected [Order('A1', 'eu', 1000)]
> ```
>
> **Expected:** every method returns consistent numbers no matter how many times it is called or whether
> the report was built from a list or from the streaming parser. Pages are numbered from 1; the page
> count includes a final partial page.

## Your task
Fix `exercise.py` so `test_exercise.py` passes. Keep the fix small and keep `parse_orders` a streaming
generator (a test checks it). Two tests already pass; keep them passing.

Notice *why* the first symptom is so confusing: the first number computed is right and every later
one is wrong. When you find the cause, check the summary's key order to see which call ran first.
