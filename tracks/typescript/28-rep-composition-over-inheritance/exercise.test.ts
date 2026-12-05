import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { email, slack, sms, withLogging, withRetry } from "./exercise.ts"
import type { Notifier, Transport } from "./exercise.ts"

// A fake transport that fails the first `failures` calls, then records deliveries.
function fakeTransport(failures = 0) {
  const sent: [string, string][] = []
  let calls = 0
  const transport: Transport = (address, body) => {
    calls++
    if (calls <= failures) throw new Error(`network down (call ${calls})`)
    sent.push([address, body])
  }
  return { transport, sent, calls: () => calls }
}

test("pinned: email and slack formatting", () => {
  const t = fakeTransport()
  email(t.transport).send("ops@example.com", "disk full")
  slack(t.transport).send("#ops", "disk full")
  assert.deepEqual(t.sent, [["ops@example.com", "Subject: [alert]\n\ndisk full"], ["#ops", ":rotating_light: disk full"]])
})

test("pinned: retry gives up after the given number of attempts", () => {
  const ok = fakeTransport(2)
  withRetry(slack(ok.transport), 3).send("#ops", "cpu hot")
  assert.deepEqual(ok.sent, [["#ops", ":rotating_light: cpu hot"]])
  const down = fakeTransport(5)
  assert.throws(() => withRetry(email(down.transport), 3).send("a@b.c", "x"), /call 3/)
  assert.equal(down.calls(), 3)
})

test("pinned: logging records successful sends only", () => {
  const log: string[] = []
  const t = fakeTransport(1)
  const n: Notifier = withLogging(withRetry(slack(t.transport), 3), log)
  n.send("#ops", "up again")
  assert.deepEqual(log, ["sent to #ops"])
  assert.throws(() => withLogging(email(fakeTransport(9).transport), log).send("a@b.c", "x"))
  assert.deepEqual(log, ["sent to #ops"])
})

test("new: SMS truncates to 160 characters and composes with the same wrappers", () => {
  const t = fakeTransport(1)
  const log: string[] = []
  withLogging(withRetry(sms(t.transport), 2), log).send("+15550100", "x".repeat(200))
  assert.deepEqual(t.sent, [["+15550100", "x".repeat(160)]])
  assert.deepEqual(log, ["sent to +15550100"])
})

test("structure: no class hierarchy left", () => {
  const code = readFileSync("exercise.ts", "utf8").replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, "")
  assert.doesNotMatch(code, /\bextends\b/)
  assert.doesNotMatch(code, /\bclass\b/)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(n: Notifier) {
  // @ts-expect-error a Notifier exposes send only; formatting is an internal detail
  n.format("x")
  // @ts-expect-error wrappers take a Notifier, not a transport function
  withRetry(fakeTransport().transport, 3)
}
