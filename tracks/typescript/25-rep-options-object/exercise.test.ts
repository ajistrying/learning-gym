import { test } from "node:test"
import assert from "node:assert/strict"
import { scheduleJob } from "./exercise.ts"

const defaults = { retries: 3, timeoutMs: 30_000, priority: "normal", notifyOnFailure: false, tags: [], maxConcurrent: 1 }

test("pinned: no options means all defaults", () => {
  assert.deepEqual(scheduleJob("cleanup", "*/5 * * * *"), { name: "cleanup", cron: "*/5 * * * *", ...defaults })
})

test("pinned: options override only what they name", () => {
  assert.deepEqual(scheduleJob("nightly-report", "0 2 * * *", { timeoutMs: 60_000, notifyOnFailure: true }), {
    name: "nightly-report", cron: "0 2 * * *", ...defaults, timeoutMs: 60_000, notifyOnFailure: true,
  })
  assert.equal(scheduleJob("x", "* * * * *", { retries: 0 }).retries, 0, "0 is a value, not a missing option")
  assert.deepEqual(scheduleJob("x", "* * * * *", { tags: ["billing"], priority: "high" }).tags, ["billing"])
})

test("an explicitly undefined option still gets its default", () => {
  assert.equal(scheduleJob("x", "* * * * *", { retries: undefined }).retries, 3)
})

test("pinned: a blank name is rejected", () => {
  assert.throws(() => scheduleJob("  ", "* * * * *"), /name is required/)
})

test("new option: maxConcurrent, default 1", () => {
  assert.equal(scheduleJob("x", "* * * * *").maxConcurrent, 1)
  assert.equal(scheduleJob("x", "* * * * *", { maxConcurrent: 4 }).maxConcurrent, 4)
})

test("structure: at most 3 parameters (name, cron, options)", () => {
  assert.ok(scheduleJob.length <= 3, `scheduleJob declares ${scheduleJob.length} required parameters`)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error the positional tail is gone
  scheduleJob("nightly-report", "0 2 * * *", undefined, 60_000)
  // @ts-expect-error a typo in an option name is caught (excess property check)
  scheduleJob("x", "* * * * *", { priorty: "high" })
  // @ts-expect-error option values keep their types
  scheduleJob("x", "* * * * *", { priority: "urgent" })
}
