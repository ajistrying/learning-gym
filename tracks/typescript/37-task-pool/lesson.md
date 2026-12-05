# Task pool: concurrency limit, priorities, onIdle

`mapLimit` (TS 15) limits concurrency for a list you know up front. A **task pool** (a "promise
queue", like the `p-queue` package) accepts work over time: an upload manager, a crawler, a job
runner. Callers `add` tasks whenever they like and each gets back a promise of *its own* result.

**First principles**

- **The task is a function, not a promise.** `pool.add(() => fetch(url))`, never `pool.add(fetch(url))`:
  a promise is already running when it exists (TS 15), so the pool could not delay it. The pool
  decides *when* to call the function.
- **Two pieces of state:** a queue of jobs waiting to start and a count of jobs running. After every
  `add` and every completion, run a `drain` step: while `running < concurrency` and the queue isn't
  empty, start the next job.
- **Hand the result back.** `add` returns `new Promise((resolve, reject) => ...)` and the job, when it
  eventually runs, pipes the task's outcome into that `resolve`/`reject`. Capturing a promise's
  resolvers to call later is the core trick of most async utilities.
- **Failures are per task.** One task rejecting rejects its caller's promise only; the slot is freed
  either way (`finally`). A task that *throws synchronously* instead of returning a rejected promise
  must not break the pool: `Promise.resolve().then(task)` turns both into a rejection.
- **Priorities.** Keep the queue sorted, highest priority first; insert a new job *after* every job
  of equal priority so equal priorities stay first-in, first-out (a "stable" order).
- **`onIdle()`** resolves when nothing is queued or running: immediately if that's already true,
  otherwise store its resolver and call it from `drain` when the pool empties.

## Your task

In `exercise.ts`, implement `class TaskPool`:

- `constructor({ concurrency })`: `RangeError` unless `concurrency` is an integer >= 1.
- `add<T>(task: () => Promise<T>, { priority = 0 }?): Promise<T>`: resolves/rejects with the task's
  outcome. At most `concurrency` tasks run at once; a free slot is filled right away. Higher `priority`
  starts first; equal priorities in the order added.
- `onIdle(): Promise<void>`: resolves when the queue is empty and no task is running (even if the last
  task failed).
- `get size()` (waiting) and `get pending()` (running).

Use `#private` fields (no parameter properties in this gym).

## How this connects

- **python/33-async-bounded-concurrency**: `asyncio.Semaphore` plus `asyncio.PriorityQueue` with worker
  tasks; `queue.join()` is `onIdle()`. Python's priority queue pops the *lowest* number first.
- **TS 15 (mapLimit)**: the same limiter, but here the input never ends, so you can't pre-start N workers.
- **TS 36 (retry)**: compose them: `pool.add(() => retry(fetchPage, opts))` gives limited concurrency
  *and* resilient calls.
