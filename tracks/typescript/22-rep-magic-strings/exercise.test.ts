import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { Channel, Priority, escalate, queueFor, slaHours } from "./exercise.ts"

test("pinned: SLA hours", () => {
  assert.equal(slaHours(Priority.Low), 72)
  assert.equal(slaHours(Priority.Normal), 24)
  assert.equal(slaHours(Priority.Urgent), 4)
})

test("pinned: queue routing", () => {
  assert.equal(queueFor({ id: 1, priority: Priority.Urgent, channel: Channel.Phone }), "escalations")
  assert.equal(queueFor({ id: 2, priority: Priority.Low, channel: Channel.Phone }), "voice")
  assert.equal(queueFor({ id: 3, priority: Priority.Normal, channel: Channel.Chat }), "live")
  assert.equal(queueFor({ id: 4, priority: Priority.Low, channel: Channel.Chat }), "general")
  assert.equal(queueFor({ id: 5, priority: Priority.Normal, channel: Channel.Email }), "general")
})

test("pinned: escalation below urgent", () => {
  assert.equal(escalate(Priority.Low), Priority.Normal)
  assert.equal(escalate(Priority.Normal), Priority.Urgent)
})

test("the const objects hold the wire values", () => {
  assert.deepEqual(Priority, { Low: "low", Normal: "normal", Urgent: "urgent", Critical: "critical" })
  assert.deepEqual(Channel, { Email: "email", Phone: "phone", Chat: "chat" })
})

test("new: critical priority (1h SLA, oncall queue, top of the escalation ladder)", () => {
  assert.equal(slaHours(Priority.Critical), 1)
  assert.equal(queueFor({ id: 6, priority: Priority.Critical, channel: Channel.Phone }), "oncall")
  assert.equal(escalate(Priority.Urgent), Priority.Critical)
  assert.equal(escalate(Priority.Critical), Priority.Critical)
})

test("structure: each priority/channel string literal appears exactly once in exercise.ts", () => {
  const code = readFileSync("exercise.ts", "utf8").replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, "")
  for (const word of ["low", "normal", "urgent", "critical", "email", "phone", "chat"]) {
    const n = code.match(new RegExp(`["'\`]${word}["'\`]`, "g"))?.length ?? 0
    assert.equal(n, 1, `"${word}" appears ${n} times`)
  }
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  const someString: string = "low"
  // @ts-expect-error typos no longer compile
  slaHours("urgnt")
  // @ts-expect-error an arbitrary string is not a Priority
  slaHours(someString)
  // @ts-expect-error no such channel
  queueFor({ id: 1, priority: Priority.Low, channel: "fax" })
  // @ts-expect-error escalate returns a Priority, not any string
  const s: "low" = escalate(Priority.Low)
  void s
}
