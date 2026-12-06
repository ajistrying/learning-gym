import { afterEach, beforeEach, describe, mock, test } from "node:test"
import assert from "node:assert/strict"
import { retry, TtlCache } from "./impl.ts"

// setImmediate is deliberately NOT faked, so this waits until every pending promise callback has run.
const flush = () => new Promise<void>((resolve) => setImmediate(resolve))

beforeEach(() => mock.timers.enable({ apis: ["setTimeout", "Date"], now: 0 }))
afterEach(() => mock.timers.reset())

/** fn that fails the first `failures` calls with "boom <n>", then resolves "ok". */
function flaky(failures: number) {
  let n = 0
  return mock.fn(async () => {
    n++
    if (n <= failures) throw new Error(`boom ${n}`)
    return "ok"
  })
}

describe("retry", () => {
  test("resolves with fn's value when the first attempt succeeds, without retrying", async () => {
    const fn = flaky(0)
    assert.equal(await retry(fn, { attempts: 3, delayMs: 100 }), "ok")
    assert.equal(fn.mock.callCount(), 1)
  })

  test("waits exactly delayMs after a failure before trying again, then resolves", async () => {
    const fn = flaky(1)
    const result = retry(fn, { attempts: 3, delayMs: 100 })
    await flush()
    assert.equal(fn.mock.callCount(), 1)
    mock.timers.tick(99)
    await flush()
    assert.equal(fn.mock.callCount(), 1, "retried too early")
    mock.timers.tick(1)
    await flush()
    assert.equal(fn.mock.callCount(), 2)
    assert.equal(await result, "ok")
  })

  test("succeeds on the last allowed attempt", async () => {
    const fn = flaky(2)
    const result = retry(fn, { attempts: 3, delayMs: 100 })
    for (let i = 0; i < 2; i++) {
      await flush()
      mock.timers.tick(100)
    }
    assert.equal(await result, "ok")
    assert.equal(fn.mock.callCount(), 3)
  })

  test("gives up after `attempts` calls and rejects with the last error", async () => {
    const fn = flaky(Infinity)
    // Attach the rejection check BEFORE moving time, so the rejection is never unhandled.
    const rejected = assert.rejects(retry(fn, { attempts: 3, delayMs: 100 }), { message: "boom 3" })
    for (let i = 0; i < 5; i++) {
      await flush()
      mock.timers.tick(100)
    }
    await rejected
    assert.equal(fn.mock.callCount(), 3)
  })
})

describe("TtlCache", () => {
  test("returns an entry until ttlMs have passed, and not from that moment on", () => {
    const cache = new TtlCache<number>(1000)
    cache.set("a", 1)
    mock.timers.tick(999)
    assert.equal(cache.get("a"), 1)
    mock.timers.tick(1)
    assert.equal(cache.get("a"), undefined)
  })

  test("setting a key again restarts its clock", () => {
    const cache = new TtlCache<number>(1000)
    cache.set("a", 1)
    mock.timers.tick(600)
    cache.set("a", 2)
    mock.timers.tick(600)
    assert.equal(cache.get("a"), 2)
  })

  test("unknown keys are undefined", () => {
    assert.equal(new TtlCache<number>(1000).get("nope"), undefined)
  })
})
