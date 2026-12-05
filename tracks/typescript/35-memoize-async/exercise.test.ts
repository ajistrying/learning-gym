import { test } from "node:test"
import assert from "node:assert/strict"
import { memoizeAsync } from "./exercise.ts"
import type { Clock } from "./exercise.ts"

// Deterministic: a settable clock and promises the test resolves by hand. No timers anywhere.
function fakeClock(start = 0) {
  const c: { t: number; clock: Clock } = { t: start, clock: { now: () => c.t } }
  return c
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (error: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

const flush = () => new Promise((r) => setImmediate(r))

test("a second call within the TTL reuses the value", async () => {
  const c = fakeClock()
  const calls: string[] = []
  const getUser = memoizeAsync(async (id: string) => (calls.push(id), { id }), { ttlMs: 1000, clock: c.clock })
  const first = await getUser("u1")
  c.t = 999
  const second = await getUser("u1")
  assert.equal(second, first, "the very same object")
  assert.deepEqual(calls, ["u1"])
})

test("the entry expires ttlMs after the value arrived", async () => {
  const c = fakeClock()
  let n = 0
  const next = memoizeAsync(async () => ++n, { ttlMs: 500, clock: c.clock })
  assert.equal(await next(), 1)
  c.t = 499
  assert.equal(await next(), 1)
  c.t = 500
  assert.equal(await next(), 2)
})

test("TTL counts from resolution, not from the request", async () => {
  const c = fakeClock()
  const slow = deferred<string>()
  let calls = 0
  const load = memoizeAsync(() => (calls++, slow.promise), { ttlMs: 500, clock: c.clock })
  const p = load()
  c.t = 900
  slow.resolve("v")
  assert.equal(await p, "v")
  c.t = 1300 // 1300ms after the request, but only 400ms after the value arrived
  assert.equal(await load(), "v")
  assert.equal(calls, 1)
})

test("concurrent calls share one in-flight request", async () => {
  const c = fakeClock()
  const d = deferred<number>()
  let calls = 0
  const load = memoizeAsync((_id: string) => (calls++, d.promise), { ttlMs: 10, clock: c.clock })
  const a = load("x")
  c.t = 5000 // long past the TTL, but the first request hasn't finished: still share it
  const b = load("x")
  assert.equal(calls, 1)
  d.resolve(42)
  assert.deepEqual(await Promise.all([a, b]), [42, 42])
})

test("failures are shared by concurrent callers but not cached", async () => {
  const c = fakeClock()
  const attempts: Array<ReturnType<typeof deferred<string>>> = []
  const load = memoizeAsync(() => {
    const d = deferred<string>()
    attempts.push(d)
    return d.promise
  }, { ttlMs: 1000, clock: c.clock })
  const a = load()
  const b = load()
  attempts[0]?.reject(new Error("down"))
  await assert.rejects(a, /down/)
  await assert.rejects(b, /down/)
  await flush()
  const retry = load()
  assert.equal(attempts.length, 2, "the next call tries again")
  attempts[1]?.resolve("up")
  assert.equal(await retry, "up")
})

test("different arguments are cached separately", async () => {
  const calls: number[][] = []
  const add = memoizeAsync(async (a: number, b: number) => (calls.push([a, b]), a + b), { ttlMs: 1000, clock: fakeClock().clock })
  assert.equal(await add(1, 2), 3)
  assert.equal(await add(2, 1), 3)
  assert.equal(await add(1, 2), 3)
  assert.deepEqual(calls, [[1, 2], [2, 1]])
})

test("a custom key decides what counts as the same call", async () => {
  let calls = 0
  const load = memoizeAsync(async (q: { id: string; traceId: string }) => (calls++, q.id), {
    ttlMs: 1000,
    clock: fakeClock().clock,
    key: (q) => q.id,
  })
  await load({ id: "a", traceId: "t1" })
  await load({ id: "a", traceId: "t2" })
  assert.equal(calls, 1)
})

test("clear() forgets everything", async () => {
  let n = 0
  const next = memoizeAsync(async () => ++n, { ttlMs: 1000, clock: fakeClock().clock })
  await next()
  next.clear()
  assert.equal(await next(), 2)
})

test("defaults to the real clock when none is injected", async () => {
  let n = 0
  const next = memoizeAsync(async () => ++n, { ttlMs: 60_000 })
  assert.equal(await next(), 1)
  assert.equal(await next(), 1)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export async function typeTests() {
  const getUser = memoizeAsync(async (id: string) => ({ id, name: "A" }), { ttlMs: 1 })
  const name: string = (await getUser("u1")).name
  // @ts-expect-error parameter types are kept
  getUser(1)
  // @ts-expect-error the key function sees the same parameters
  memoizeAsync(async (id: string) => id, { ttlMs: 1, key: (id: number) => String(id) })
  // @ts-expect-error ttlMs is required
  memoizeAsync(async () => 1, {})
  return name
}
