"""Reference review of pr.py (related products and feed export)."""
from review import Comment

REVIEW: list[Comment] = [
    Comment(26, "blocker",
            "Loads all of order_lines (80M rows) into Python on every cache miss, i.e. on every first view "
            "of each product. That's gigabytes of tuples per request and an OOM-kill under load. Let the "
            "database do the work: SELECT ol2.sku, COUNT(*) FROM order_lines ol1 JOIN order_lines ol2 "
            "ON ol2.order_id = ol1.order_id AND ol2.sku != ol1.sku WHERE ol1.sku = ? GROUP BY ol2.sku "
            "ORDER BY COUNT(*) DESC LIMIT ?, with an index on (sku, order_id) and on order_id. Better "
            "still, precompute the pairs nightly."),
    Comment(31, "blocker",
            "Quadratic hot path: for each matching order this scans every line again, O(orders_with_sku x "
            "all_lines). A popular SKU in 50k orders x 80M lines is 4e12 comparisons. Even in Python, group "
            "once: build order_id -> [skus] in one pass, or (better) the GROUP BY query above."),
    Comment(17, "major",
            "Unbounded module-level cache: one entry per (sku, limit) forever, so memory grows with the "
            "catalogue (and with any `limit` value a client sends) until the worker restarts, and results "
            "never refresh as new orders arrive. Use a bounded cache with a TTL (functools.lru_cache has "
            "maxsize but no TTL; a small TTL cache or Redis with expiry), and don't key on raw limit."),
    Comment(50, "minor",
            "The same pattern is rebuilt and re-compiled for every product. re caches compiled patterns, "
            "but the join over all banned words still runs per product, and a large word list evicts "
            "the cache. Build and compile it once before the loop (or once per word-list change)."),
    Comment(35, "minor",
            "Sorts every co-purchased SKU to keep 10. Use counts.most_common(limit) (heapq-based, "
            "O(n log k)); same result, clearer."),
    Comment(36, "minor",
            "One query per related product (an N+1 of size `limit`). Fetch them in one "
            "`WHERE sku IN (...)` query and reorder by rank."),
    Comment(58, "minor",
            "Builds the whole feed (2M products) as one string by repeated +=, so peak memory is the full "
            "file and the copy cost depends on CPython's in-place optimisation. Titles with commas or "
            "quotes also break the CSV. Stream rows with csv.writer to a file object."),
]
