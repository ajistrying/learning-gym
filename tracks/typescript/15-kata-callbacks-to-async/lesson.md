# Kata: callback pyramid to async/await

Before promises, Node code passed a **callback** as the last argument: `getUser(id, (err, user) => ...)`.
Chain three of those and you get the *pyramid of doom* in `exercise.ts`: each step nests one level
deeper, every level repeats `if (err) return done(err)`, and the easy thing to write is the slow
thing (steps that could run together run one after another).

A **Promise** is a value representing a result that will arrive later (or fail). `async`/`await` lets
you write promise code top to bottom, like Python's `asyncio`:

| Python | TypeScript |
|---|---|
| `async def f() -> User` | `async function f(): Promise<User>` |
| `await coro` | `await promise` |
| `asyncio.gather(a, b)` | `Promise.all([a, b])` |
| `raise` inside `async def` | the returned promise **rejects**; `try/catch` around `await` catches it |
| `asyncio.Semaphore(n)` | no built-in; write a small limiter (below) |

Big difference: a JS promise **starts running when you create it**, not when you `await` it.
`const a = getOrders(); const b = getRecs(); await Promise.all([a, b])` runs both at once;
`await getOrders(); await getRecs()` runs them in sequence. `Promise.all` keeps input order and
rejects as soon as any input rejects.

**Refactoring path:** wrap the callback API once (`promisify`), rewrite the logic with `await`, then
look for independent steps to run together.

**Concurrency limits.** `Promise.all(items.map(fetch))` fires *everything* at once, which is how you
DOS your own database. A limiter runs at most `limit` tasks at a time: start `limit` "workers", each
of which loops "take the next index, await its task, store the result". JavaScript is single-threaded,
so `const i = next++` can't race between awaits.

The tests use fake APIs that just `await Promise.resolve()` a few times: no timers, fully
deterministic, and the call log shows exactly what ran concurrently.

## Your task

In `exercise.ts`:

1. `promisify<A extends unknown[], T>(fn: (...args: [...A, Callback<T>]) => void): (...args: A) => Promise<T>`:
   the returned function calls `fn` with the args plus a callback; resolve with the value, or reject
   with the error. (Node ships `util.promisify`; write your own to see the types.)
2. Export a promise-based `type Api` (`getUser(id): Promise<User>`, `getOrders(userId): Promise<Order[]>`,
   `getRecommendations(segment): Promise<string[]>`) and rewrite
   `loadDashboard(userId: string, api: Api): Promise<Dashboard>` with `async/await`. Orders and
   recommendations must be fetched **concurrently**; keep the first 3 recommendations; errors reject.
3. `mapLimit<T, R>(items: readonly T[], limit: number, fn: (item: T, index: number) => Promise<R>): Promise<R[]>`:
   results in input order, never more than `limit` calls in flight, start the next item as soon as one
   finishes, reject if any call rejects, and reject with a `RangeError` when `limit` is not an integer >= 1.

## How this connects

- **Generics** from the foundations module: `promisify`'s variadic tuple `[...A, Callback<T>]`
  infers "all arguments except the last callback".
- **TS 07 (Result)**: a rejected promise is the async equivalent of an `Err`; the inventory
  project (19-20) returns `Promise<Result<...>>` to keep expected failures out of `catch`.
- **Structural DI**: `loadDashboard` takes an `Api` parameter, so the tests pass fakes. No mocking
  library needed.
