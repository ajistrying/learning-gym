// Write node:test tests for ./impl.ts (read impl.ts for the spec; don't edit it).
//
// Real time makes tests slow and flaky, so freeze it: fake timers are on for every test below, and
// time only moves when you call mock.timers.tick(ms). `gym check` runs your tests against impl.ts
// (must pass) and against planted buggy variants (each must make at least one test fail).
import { afterEach, beforeEach, describe, mock, test } from "node:test"
import assert from "node:assert/strict"
import { retry, TtlCache } from "./impl.ts"

// setImmediate is deliberately NOT faked, so this waits until every pending promise callback has run.
// Call it after starting or advancing async code, before you assert on what happened.
const flush = () => new Promise<void>((resolve) => setImmediate(resolve))

beforeEach(() => mock.timers.enable({ apis: ["setTimeout", "Date"], now: 0 }))
afterEach(() => mock.timers.reset())

describe("retry", () => {
  test("resolves with fn's value when the first attempt succeeds", async () => {
    const fn = mock.fn(async () => "ok")
    assert.equal(await retry(fn, { attempts: 3, delayMs: 100 }), "ok")
  })

  // TODO: failures then success, the wait between attempts (to the millisecond), giving up, which error.
})

describe("TtlCache", () => {
  // TODO: when exactly an entry expires, and what setting a key again does.
})
