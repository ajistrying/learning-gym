# Design interview: task scheduler with retries

## The prompt
> "Build a job scheduler. You can schedule a task to run at a given time with a priority. Something
> calls `tick()` periodically and due tasks run. Tasks can fail; retry them sensibly."

## Clarify first
- *Who drives time?* An injected clock. `tick()` reads it **once** and runs everything due at
  that instant. No threads, no sleeping.
- *Order of due tasks?* Highest `priority` number first. Equal priorities run in the order they
  were scheduled (FIFO). Among due tasks, `run_at` does **not** affect order: priority wins.
- *What counts as failure?* The task callable raises an `Exception`. The scheduler must survive it
  and keep running the other due tasks.
- *Retry policy?* Exponential backoff: after the n-th failed attempt, retry at
  `now + base_delay * 2 ** (n - 1)` (1 s, 2 s, 4 s ... with the default). After `max_attempts`
  failed attempts in total, stop and record a **dead letter**.
- *Does a retry keep its place in line?* No: it is re-queued as if newly scheduled at the moment it
  failed, so it goes behind tasks of the same priority that were already scheduled.

## Design sketch
```
schedule() ─► waiting heap  (run_at, seq, task)           ordered by time
                   │ tick(): pop everything with run_at <= now
                   ▼
              ready heap    (-priority, seq, task)         ordered by priority, then FIFO
                   │ run each; on failure:
                   ├── attempts < max ─► back to waiting at now + backoff, new seq
                   └── attempts == max ─► dead_letters
```
- `heapq` gives O(log n) push/pop. The `seq` from `itertools.count()` breaks ties FIFO and stops
  Python from ever comparing two task objects.
- A small mutable `@dataclass` holds the task's name, callable, priority and attempt count; a
  frozen `DeadLetter` records the outcome.
- Two heaps keep the two orderings honest. A single list sorted on every tick also works and is
  fine to mention as the "make it work first" version.

## Your task (`exercise.py`)
1. `DeadLetter`: frozen dataclass with `name: str`, `attempts: int`, `error: Exception` (the last
   exception raised).
2. `Scheduler(clock: Callable[[], float], max_attempts: int = 3, base_delay: float = 1.0)`. Raise
   `ValueError` if `max_attempts < 1` or `base_delay <= 0`.
3. `schedule(name: str, fn: Callable[[], None], run_at: float, priority: int = 0) -> None`.
   Names need not be unique.
4. `tick() -> list[str]`: read the clock once; run every task with `run_at <= now`, ordered by
   priority (highest first) then FIFO; return the names of the tasks run in this tick, **in run
   order, including the ones that failed**. Nothing due returns `[]`.
5. A failed task is retried per the backoff rule above; a retry is never run in the same tick it
   failed in. After `max_attempts` total failures it is appended to `self.dead_letters:
   list[DeadLetter]` (in the order they died) and never runs again.
6. `pending() -> int`: how many tasks are waiting to run (including scheduled retries).

## Follow-ups an interviewer asks
- **Many workers.** Move the queue to a store with atomic claims: Postgres `SELECT ... FOR UPDATE
  SKIP LOCKED`, Redis sorted sets, or a broker like SQS/RabbitMQ with visibility timeouts.
- **At-least-once means duplicates.** A worker can crash after running the task but before acking.
  Make tasks idempotent (idempotency keys).
- **Thundering herd.** Many tasks failing on the same outage retry in lock-step; add jitter to the
  backoff.
- **Long-running tasks.** `tick()` runs tasks inline; real schedulers hand them to a worker pool
  and enforce timeouts.
