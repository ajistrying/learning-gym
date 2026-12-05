import { test } from "node:test"
import assert from "node:assert/strict"
import { TaskPool } from "./exercise.ts"

// Tasks finish when the test says so: no timers, fully deterministic.
function deferred<T = void>() {
  let resolve!: (value: T) => void
  let reject!: (error: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}
const flush = () => new Promise((r) => setImmediate(r))

function controlledTask(log: string[], name: string) {
  const d = deferred<string>()
  const task = () => {
    log.push(`start:${name}`)
    return d.promise.then((v) => (log.push(`end:${name}`), v))
  }
  return { task, finish: () => d.resolve(name), fail: (e: Error) => d.reject(e) }
}

test("add resolves with the task's value", async () => {
  const pool = new TaskPool({ concurrency: 2 })
  assert.equal(await pool.add(async () => 42), 42)
})

test("never runs more than `concurrency` tasks; starts the next as soon as one ends", async () => {
  const log: string[] = []
  const pool = new TaskPool({ concurrency: 2 })
  const [a, b, c] = ["a", "b", "c"].map((n) => controlledTask(log, n))
  const results = [a, b, c].map((t) => pool.add(t!.task))
  await flush()
  assert.deepEqual(log, ["start:a", "start:b"])
  assert.equal(pool.pending, 2)
  assert.equal(pool.size, 1)
  b!.finish()
  await flush()
  assert.deepEqual(log, ["start:a", "start:b", "end:b", "start:c"])
  a!.finish()
  c!.finish()
  assert.deepEqual(await Promise.all(results), ["a", "b", "c"])
  assert.equal(pool.pending, 0)
})

test("higher priority starts first; equal priorities keep insertion order", async () => {
  const log: string[] = []
  const pool = new TaskPool({ concurrency: 1 })
  const blocker = controlledTask(log, "blocker")
  pool.add(blocker.task)
  const tasks = [["low", 0], ["high1", 5], ["mid", 1], ["high2", 5], ["low2", 0]] as const
  const done = tasks.map(([name, priority]) => pool.add(async () => void log.push(name), { priority }))
  await flush()
  assert.deepEqual(log, ["start:blocker"])
  blocker.finish()
  await Promise.all(done)
  assert.deepEqual(log, ["start:blocker", "end:blocker", "high1", "high2", "mid", "low", "low2"])
})

test("a failing task rejects its own promise; the pool keeps going", async () => {
  const pool = new TaskPool({ concurrency: 1 })
  const failing = pool.add(async () => {
    throw new Error("boom")
  })
  const after = pool.add(async () => "still runs")
  await assert.rejects(failing, /boom/)
  assert.equal(await after, "still runs")
})

test("a task that throws synchronously also just rejects", async () => {
  const pool = new TaskPool({ concurrency: 1 })
  const bad = (() => {
    throw new Error("sync boom")
  }) as () => Promise<never>
  await assert.rejects(pool.add(bad), /sync boom/)
  assert.equal(await pool.add(async () => 1), 1)
})

test("onIdle waits for queued and running tasks", async () => {
  const log: string[] = []
  const pool = new TaskPool({ concurrency: 1 })
  const a = controlledTask(log, "a")
  const b = controlledTask(log, "b")
  pool.add(a.task)
  pool.add(b.task)
  let idle = false
  const idlePromise = pool.onIdle().then(() => (idle = true))
  a.finish()
  await flush()
  assert.equal(idle, false, "b is still running")
  b.finish()
  await idlePromise
  assert.equal(idle, true)
  assert.equal(pool.size + pool.pending, 0)
})

test("onIdle resolves at once when nothing is queued, and works again later", async () => {
  const pool = new TaskPool({ concurrency: 3 })
  await pool.onIdle()
  const log: string[] = []
  const t = controlledTask(log, "x")
  pool.add(t.task)
  let idle = false
  const p = pool.onIdle().then(() => (idle = true))
  await flush()
  assert.equal(idle, false)
  t.finish()
  await p
})

test("onIdle still resolves when the last task fails", async () => {
  const pool = new TaskPool({ concurrency: 1 })
  pool.add(async () => {
    throw new Error("x")
  }).catch(() => {})
  await pool.onIdle()
})

test("concurrency must be an integer >= 1", () => {
  assert.throws(() => new TaskPool({ concurrency: 0 }), RangeError)
  assert.throws(() => new TaskPool({ concurrency: 1.5 }), RangeError)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export async function typeTests(pool: TaskPool) {
  const n: number = await pool.add(async () => 1)
  // @ts-expect-error the result type follows the task
  const s: string = await pool.add(async () => 1)
  // @ts-expect-error priority is a number
  pool.add(async () => 1, { priority: "high" })
  // @ts-expect-error size is read-only
  pool.size = 3
  return [n, s]
}
