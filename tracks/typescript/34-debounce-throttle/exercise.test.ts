import { afterEach, beforeEach, describe, mock, test } from "node:test"
import assert from "node:assert/strict"
import { debounce, throttle } from "./exercise.ts"

// Fake timers: setTimeout and Date only move when the test calls mock.timers.tick(ms).
beforeEach(() => mock.timers.enable({ apis: ["setTimeout", "Date"], now: 0 }))
afterEach(() => mock.timers.reset())
// One millisecond at a time, so Date.now() inside a timer callback is the time it was due.
const tick = (ms: number) => {
  for (let i = 0; i < ms; i++) mock.timers.tick(1)
}

function recorder() {
  const calls: Array<[number, number]> = [] // [value, time]
  return { calls, fn: (n: number) => void calls.push([n, Date.now()]) }
}

describe("debounce", () => {
  test("runs once, with the latest args, after a quiet period", () => {
    const { calls, fn } = recorder()
    const d = debounce(fn, 100)
    d(1)
    tick(50)
    d(2)
    tick(99)
    assert.deepEqual(calls, [])
    tick(1)
    assert.deepEqual(calls, [[2, 150]])
  })

  test("every call restarts the wait", () => {
    const { calls, fn } = recorder()
    const d = debounce(fn, 100)
    for (let i = 0; i < 5; i++) {
      d(i)
      tick(90)
    }
    assert.deepEqual(calls, [])
    tick(10)
    assert.deepEqual(calls, [[4, 460]])
  })

  test("separate bursts give separate calls", () => {
    const { calls, fn } = recorder()
    const d = debounce(fn, 100)
    d(1)
    tick(200)
    d(2)
    tick(100)
    assert.deepEqual(calls, [[1, 100], [2, 300]])
  })

  test("leading: fires at the start of a burst, and trailing only if called again", () => {
    const { calls, fn } = recorder()
    const d = debounce(fn, 100, { leading: true })
    d(1)
    assert.deepEqual(calls, [[1, 0]])
    tick(300)
    assert.deepEqual(calls, [[1, 0]], "a single call must not fire twice")
    d(2)
    tick(50)
    d(3)
    tick(100)
    assert.deepEqual(calls, [[1, 0], [2, 300], [3, 450]])
  })

  test("leading without trailing: only the first call of each burst", () => {
    const { calls, fn } = recorder()
    const d = debounce(fn, 100, { leading: true, trailing: false })
    d(1)
    tick(50)
    d(2)
    tick(200)
    d(3)
    tick(200)
    assert.deepEqual(calls, [[1, 0], [3, 250]])
  })

  test("cancel drops the pending call; the function keeps working", () => {
    const { calls, fn } = recorder()
    const d = debounce(fn, 100)
    d(1)
    d.cancel()
    tick(500)
    assert.deepEqual(calls, [])
    d(2)
    tick(100)
    assert.deepEqual(calls, [[2, 600]])
  })
})

describe("throttle", () => {
  test("leading and trailing by default", () => {
    const { calls, fn } = recorder()
    const t = throttle(fn, 100)
    t(1)
    tick(30)
    t(2)
    tick(30)
    t(3)
    assert.deepEqual(calls, [[1, 0]])
    tick(40)
    assert.deepEqual(calls, [[1, 0], [3, 100]])
  })

  test("a steady stream runs at most once per window", () => {
    const { calls, fn } = recorder()
    const t = throttle(fn, 100)
    for (let i = 0; i < 30; i++) {
      t(i)
      tick(10)
    }
    tick(1000)
    const times = calls.map(([, at]) => at)
    assert.deepEqual(times, [0, 100, 200, 300])
    assert.deepEqual(calls.at(-1), [29, 300], "the last call is never lost")
  })

  test("the trailing call starts a new window", () => {
    const { calls, fn } = recorder()
    const t = throttle(fn, 100)
    t(1)
    tick(50)
    t(2) // delivered at 100
    tick(60)
    t(3) // inside the window opened at 100: delivered at 200
    tick(100)
    assert.deepEqual(calls, [[1, 0], [2, 100], [3, 200]])
  })

  test("leading: false waits for the end of the window", () => {
    const { calls, fn } = recorder()
    const t = throttle(fn, 100, { leading: false })
    t(1)
    tick(50)
    t(2)
    assert.deepEqual(calls, [])
    tick(50)
    assert.deepEqual(calls, [[2, 100]])
  })

  test("trailing: false drops calls inside the window", () => {
    const { calls, fn } = recorder()
    const t = throttle(fn, 100, { trailing: false })
    t(1)
    tick(50)
    t(2)
    tick(70)
    t(3)
    tick(500)
    assert.deepEqual(calls, [[1, 0], [3, 120]])
  })

  test("cancel drops the trailing call and resets the window", () => {
    const { calls, fn } = recorder()
    const t = throttle(fn, 100)
    t(1)
    t(2)
    t.cancel()
    tick(500)
    assert.deepEqual(calls, [[1, 0]])
    t(3)
    assert.deepEqual(calls, [[1, 0], [3, 500]])
  })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  const save = debounce((id: string, n: number) => {}, 100)
  save("a", 1)
  // @ts-expect-error the wrapper keeps fn's parameter types
  save(1, "a")
  // @ts-expect-error unknown option
  throttle(() => {}, 100, { trailingEdge: true })
  save.cancel()
}
