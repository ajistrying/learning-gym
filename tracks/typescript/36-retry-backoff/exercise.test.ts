import { afterEach, beforeEach, describe, mock, test } from "node:test"
import assert from "node:assert/strict"
import { backoffDelay, defaultSleep, retry, TimeoutError } from "./exercise.ts"
import type { Sleep } from "./exercise.ts"

// Deterministic time: a fake sleep that records each delay. `instantSleep` resolves at once;
// `manualSleep` waits until the test fires it (or the signal aborts).
function instantSleep() {
  const delays: number[] = []
  const sleep: Sleep = async (ms, signal) => {
    signal.throwIfAborted()
    delays.push(ms)
  }
  return { delays, sleep }
}

function manualSleep() {
  const calls: Array<{ ms: number; fire: () => void; signal: AbortSignal }> = []
  const sleep: Sleep = (ms, signal) =>
    new Promise((resolve, reject) => {
      signal.throwIfAborted()
      calls.push({ ms, fire: resolve, signal })
      signal.addEventListener("abort", () => reject(signal.reason), { once: true })
    })
  return { calls, sleep }
}

// Lets every pending promise callback run (one macrotask turn). No time passes.
const flush = () => new Promise((r) => setImmediate(r))
const noJitter = (d: number) => d

function failTimes(n: number, value = "ok") {
  const attempts: number[] = []
  const fn = async (attempt: number) => {
    attempts.push(attempt)
    if (attempt <= n) throw new Error(`fail ${attempt}`)
    return value
  }
  return { attempts, fn }
}

describe("backoff", () => {
  test("backoffDelay doubles from baseMs and is capped by maxMs", () => {
    assert.deepEqual([1, 2, 3, 4, 5].map((n) => backoffDelay(n, 100)), [100, 200, 400, 800, 1600])
    assert.deepEqual([1, 2, 3, 4].map((n) => backoffDelay(n, 100, 250)), [100, 200, 250, 250])
  })

  test("returns the first success without sleeping", async () => {
    const { delays, sleep } = instantSleep()
    const { attempts, fn } = failTimes(0)
    assert.equal(await retry(fn, { retries: 3, baseMs: 100, sleep, jitter: noJitter }), "ok")
    assert.deepEqual(attempts, [1])
    assert.deepEqual(delays, [])
  })

  test("retries with exponential delays until it succeeds", async () => {
    const { delays, sleep } = instantSleep()
    const { attempts, fn } = failTimes(2)
    assert.equal(await retry(fn, { retries: 3, baseMs: 100, sleep, jitter: noJitter }), "ok")
    assert.deepEqual(attempts, [1, 2, 3])
    assert.deepEqual(delays, [100, 200])
  })

  test("gives up after `retries` retries with the last error", async () => {
    const { delays, sleep } = instantSleep()
    const { attempts, fn } = failTimes(99)
    await assert.rejects(retry(fn, { retries: 3, baseMs: 100, maxMs: 300, sleep, jitter: noJitter }), {
      message: "fail 4",
    })
    assert.deepEqual(attempts, [1, 2, 3, 4])
    assert.deepEqual(delays, [100, 200, 300])
  })

  test("retries: 0 means one attempt", async () => {
    const { attempts, fn } = failTimes(1)
    await assert.rejects(retry(fn, { retries: 0, baseMs: 100, sleep: instantSleep().sleep }), /fail 1/)
    assert.deepEqual(attempts, [1])
  })

  test("the jitter function shapes every delay", async () => {
    const { delays, sleep } = instantSleep()
    await retry(failTimes(2).fn, { retries: 2, baseMs: 100, sleep, jitter: (d) => d / 2 })
    assert.deepEqual(delays, [50, 100])
  })

  test("default jitter is 'full jitter': random in [0, delay)", async (t) => {
    t.mock.method(Math, "random", () => 0.25)
    const { delays, sleep } = instantSleep()
    await retry(failTimes(2).fn, { retries: 2, baseMs: 100, sleep })
    assert.deepEqual(delays, [25, 50])
  })

  test("shouldRetry can stop early; it sees the error and attempt number", async () => {
    const seen: Array<[string, number]> = []
    const { attempts, fn } = failTimes(99)
    await assert.rejects(
      retry(fn, {
        retries: 5,
        baseMs: 1,
        sleep: instantSleep().sleep,
        shouldRetry: (e, attempt) => (seen.push([(e as Error).message, attempt]), attempt < 2),
      }),
      /fail 2/,
    )
    assert.deepEqual(attempts, [1, 2])
    assert.deepEqual(seen, [["fail 1", 1], ["fail 2", 2]])
  })

  test("rejects a negative or fractional retry count", async () => {
    await assert.rejects(retry(async () => 1, { retries: -1, baseMs: 1 }), RangeError)
    await assert.rejects(retry(async () => 1, { retries: 1.5, baseMs: 1 }), RangeError)
  })
})

describe("cancellation", () => {
  test("an already-aborted signal rejects without calling fn", async () => {
    const controller = new AbortController()
    controller.abort(new Error("user left"))
    let called = false
    await assert.rejects(
      retry(async () => (called = true), { retries: 3, baseMs: 1, signal: controller.signal }),
      /user left/,
    )
    assert.equal(called, false)
  })

  test("aborting during the backoff wait stops further attempts", async () => {
    const controller = new AbortController()
    const { calls, sleep } = manualSleep()
    const { attempts, fn } = failTimes(99)
    const p = retry(fn, { retries: 5, baseMs: 100, jitter: noJitter, sleep, signal: controller.signal })
    await flush()
    assert.deepEqual(calls.map((c) => c.ms), [100])
    controller.abort(new Error("cancelled"))
    await assert.rejects(p, /cancelled/)
    assert.deepEqual(attempts, [1])
  })

  test("aborting during an attempt rejects at once and aborts the attempt's signal", async () => {
    const controller = new AbortController()
    let attemptSignal: AbortSignal | undefined
    const p = retry(
      (_attempt, signal) => {
        attemptSignal = signal
        return new Promise<string>(() => {}) // ignores the signal: retry must not wait for it
      },
      { retries: 5, baseMs: 1, sleep: instantSleep().sleep, signal: controller.signal },
    )
    await flush()
    assert.equal(attemptSignal?.aborted, false)
    controller.abort(new Error("stop"))
    await assert.rejects(p, /stop/)
    assert.equal(attemptSignal?.aborted, true)
  })
})

describe("timeout", () => {
  test("an attempt slower than timeoutMs fails with TimeoutError and is retried", async () => {
    const { calls, sleep } = manualSleep()
    const signals: AbortSignal[] = []
    const p = retry(
      (attempt, signal) => {
        signals.push(signal)
        return attempt === 1 ? new Promise<string>(() => {}) : Promise.resolve("second try")
      },
      { retries: 1, baseMs: 100, jitter: noJitter, sleep, timeoutMs: 50 },
    )
    await flush()
    assert.deepEqual(calls.map((c) => c.ms), [50], "the timeout is waited for with the injected sleep")
    calls[0]?.fire()
    await flush()
    assert.equal(signals[0]?.aborted, true, "the timed-out attempt is told to stop")
    assert.deepEqual(calls.map((c) => c.ms), [50, 100], "then the backoff wait")
    calls[1]?.fire()
    assert.equal(await p, "second try")
  })

  test("the last timeout is reported as a TimeoutError", async () => {
    const { calls, sleep } = manualSleep()
    const p = retry(() => new Promise<string>(() => {}), { retries: 0, baseMs: 1, sleep, timeoutMs: 50 })
    await flush()
    calls[0]?.fire()
    await assert.rejects(p, TimeoutError)
  })

  test("a fast attempt cancels its timeout wait", async () => {
    const { calls, sleep } = manualSleep()
    assert.equal(await retry(async () => "fast", { retries: 0, baseMs: 1, sleep, timeoutMs: 50 }), "fast")
    assert.equal(calls[0]?.signal.aborted, true, "otherwise a real timer would keep the process alive")
  })
})

describe("defaultSleep", () => {
  beforeEach(() => mock.timers.enable({ apis: ["setTimeout"] }))
  afterEach(() => mock.timers.reset())

  test("resolves after ms", async () => {
    let done = false
    const p = defaultSleep(100, new AbortController().signal).then(() => (done = true))
    mock.timers.tick(99)
    await flush()
    assert.equal(done, false)
    mock.timers.tick(1)
    await p
    assert.equal(done, true)
  })

  test("rejects with the abort reason", async () => {
    const controller = new AbortController()
    const p = defaultSleep(100, controller.signal)
    controller.abort(new Error("bye"))
    await assert.rejects(p, /bye/)
  })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export async function typeTests() {
  const n: number = await retry(async () => 1, { retries: 1, baseMs: 10 })
  // @ts-expect-error the result type follows fn
  const s: string = await retry(async () => 1, { retries: 1, baseMs: 10 })
  // @ts-expect-error baseMs is required
  await retry(async () => 1, { retries: 1 })
  return [n, s]
}
