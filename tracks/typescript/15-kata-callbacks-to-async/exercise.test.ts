import { test } from "node:test"
import assert from "node:assert/strict"
import { loadDashboard, mapLimit, promisify } from "./exercise.ts"
import type { Api, Callback, User } from "./exercise.ts"

// Let other pending promise callbacks run, deterministically (no timers).
const ticks = async (n: number) => {
  for (let i = 0; i < n; i++) await Promise.resolve()
}

const alice: User = { id: "u1", name: "Alice", segment: "books" }

function fakeApi(log: string[]): Api {
  return {
    async getUser(id) {
      log.push(`user:${id}`)
      await ticks(1)
      if (id !== "u1") throw new Error(`no user ${id}`)
      return alice
    },
    async getOrders(userId) {
      log.push("orders:start")
      await ticks(3)
      log.push("orders:end")
      return [{ id: "o1", total: 10 }, { id: "o2", total: 5 }]
    },
    async getRecommendations(segment) {
      log.push("recs:start")
      await ticks(3)
      log.push("recs:end")
      return [`${segment}-1`, `${segment}-2`, `${segment}-3`, `${segment}-4`]
    },
  }
}

test("promisify turns a Node-style function into a promise-returning one", async () => {
  function getUser(id: string, cb: Callback<User>): void {
    queueMicrotask(() => (id === "u1" ? cb(null, alice) : cb(new Error("missing"))))
  }
  const getUserAsync = promisify(getUser)
  assert.deepEqual(await getUserAsync("u1"), alice)
  await assert.rejects(getUserAsync("nope"), /missing/)
})

test("promisify passes every argument through", async () => {
  const add = (a: number, b: number, cb: Callback<number>) => cb(null, a + b)
  assert.equal(await promisify(add)(2, 3), 5)
})

test("loadDashboard builds the dashboard", async () => {
  const dash = await loadDashboard("u1", fakeApi([]))
  assert.deepEqual(dash, { name: "Alice", orderCount: 2, recommendations: ["books-1", "books-2", "books-3"] })
})

test("loadDashboard fetches orders and recommendations concurrently", async () => {
  const log: string[] = []
  await loadDashboard("u1", fakeApi(log))
  assert.deepEqual(log.slice(0, 3), ["user:u1", "orders:start", "recs:start"])
})

test("loadDashboard rejects with the original error", async () => {
  await assert.rejects(loadDashboard("ghost", fakeApi([])), { message: "no user ghost" })
})

test("mapLimit keeps input order and never exceeds the limit", async () => {
  let active = 0
  let maxActive = 0
  const delays = [5, 1, 4, 2, 3, 1, 2]
  const out = await mapLimit(delays, 3, async (d, i) => {
    active++
    maxActive = Math.max(maxActive, active)
    await ticks(d)
    active--
    return `${i}:${d}`
  })
  assert.deepEqual(out, ["0:5", "1:1", "2:4", "3:2", "4:3", "5:1", "6:2"])
  assert.equal(maxActive, 3)
})

test("mapLimit starts the next item as soon as a slot frees up", async () => {
  const log: string[] = []
  await mapLimit(["slow", "fast", "next"], 2, async (name) => {
    log.push(`start:${name}`)
    await ticks(name === "slow" ? 10 : 1)
    log.push(`end:${name}`)
  })
  assert.deepEqual(log.slice(0, 4), ["start:slow", "start:fast", "end:fast", "start:next"])
})

test("mapLimit with more slots than items, and with no items", async () => {
  assert.deepEqual(await mapLimit([1, 2], 10, async (n) => n * 2), [2, 4])
  assert.deepEqual(await mapLimit([], 2, async (n: number) => n), [])
})

test("mapLimit rejects if any task rejects", async () => {
  await assert.rejects(
    mapLimit([1, 2, 3], 2, async (n) => {
      await ticks(n)
      if (n === 2) throw new Error("boom")
      return n
    }),
    /boom/,
  )
})

test("mapLimit rejects a limit below 1", async () => {
  await assert.rejects(mapLimit([1], 0, async (n) => n), RangeError)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export async function typeTests(getUser: (id: string, cb: Callback<User>) => void, api: Api) {
  const user: User = await promisify(getUser)("u1")
  // @ts-expect-error the promisified function keeps its parameter types
  promisify(getUser)(42)
  // @ts-expect-error ...and its result type
  const n: number = await promisify(getUser)("u1")
  const lengths: number[] = await mapLimit(["a", "bb"], 1, async (s) => s.length)
  // @ts-expect-error mapLimit's result type follows fn's
  const wrong: string[] = await mapLimit([1, 2], 1, async (x) => x)
  // @ts-expect-error loadDashboard takes a promise-based Api, no callback
  loadDashboard("u1", api, () => {})
  return [user, n, lengths, wrong]
}
