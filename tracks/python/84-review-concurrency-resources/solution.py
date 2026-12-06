"""Reference review of pr.py (threaded webhook dispatcher)."""
from review import Comment

REVIEW: list[Comment] = [
    Comment(72, "blocker",
            "Check-then-act race: two workers can take deliveries with the same event_id (a replay while "
            "the original is still queued, or a retry), both see it missing from _delivered, and both "
            "send it. _delivered is only written after the slow POST, so the window is the whole request. "
            "Receivers ship orders on each event, so this double-ships. Claim the id under the lock before "
            "sending (with self._lock: if id in self._inflight|self._delivered: return; "
            "self._inflight.add(id)), and keep sending an idempotency key header so receivers can dedupe."),
    Comment(84, "blocker",
            "Retry storm: 10 immediate attempts with no sleep, times 16 workers, against an endpoint that "
            "is already failing: exactly the hammering the customer complained about. It also retries "
            "4xx responses that will never succeed. Use exponential backoff with jitter and a cap, retry "
            "only network errors/429/5xx (honour Retry-After), and park failures in a retry queue "
            "instead of blocking a worker for the whole loop."),
    Comment(77, "major",
            "Lost updates: `self._stats[...] += 1` is read-modify-write and runs on 16 threads without "
            "the lock (only stats() takes it), so counts drift low under load and the dashboards lie. "
            "Increment inside `with self._lock:` (or use per-thread counters summed on read)."),
    Comment(94, "major",
            "File handle leak: open() without close on every delivery. CPython closes it when the object "
            "is collected, but that's an implementation detail (not on PyPy, not with reference cycles); "
            "at thousands of deliveries per minute you risk 'Too many open files' and lost audit lines. "
            "Also 16 threads append to one file without coordination. Use `with open(...)` under a lock, "
            "or better, one logger/handler that owns the file."),
    Comment(34, "major",
            "Unbounded queue: queue.Queue() with no maxsize, so when endpoints are slow submit() never "
            "pushes back and memory grows until the process is OOM-killed, losing everything queued. "
            "Give it a maxsize and decide the policy when full (block the producer with a timeout, or "
            "persist and shed)."),
    Comment(51, "minor",
            "replay_file reads the whole dump into memory with readlines() and never closes the file. After "
            "an outage dumps are large. Iterate lazily inside `with open(path) as f: for line in f:` (and "
            "with a bounded queue, submit() then naturally paces the replay)."),
    Comment(35, "minor",
            "_delivered grows forever (one entry per event ever sent), a slow memory leak in a long-lived "
            "worker. Keep a TTL window (e.g. drop entries older than the replay horizon) or move dedupe to "
            "a store with expiry."),
]
