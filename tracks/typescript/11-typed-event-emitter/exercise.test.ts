import { test } from "node:test"
import assert from "node:assert/strict"
import { Emitter } from "./exercise.ts"

type AppEvents = {
  login: { userId: string }
  logout: { userId: string; reason: "timeout" | "manual" }
  tick: number
}

test("emit calls listeners of that event, in registration order", () => {
  const bus = new Emitter<AppEvents>()
  const seen: string[] = []
  bus.on("login", (p) => seen.push(`a:${p.userId}`))
  bus.on("login", (p) => seen.push(`b:${p.userId}`))
  bus.on("logout", (p) => seen.push(`logout:${p.reason}`))
  bus.emit("login", { userId: "u1" })
  assert.deepEqual(seen, ["a:u1", "b:u1"])
  bus.emit("logout", { userId: "u1", reason: "manual" })
  assert.deepEqual(seen, ["a:u1", "b:u1", "logout:manual"])
})

test("emitting with no listeners is a no-op", () => {
  const bus = new Emitter<AppEvents>()
  bus.emit("tick", 1)
  assert.equal(bus.listenerCount("tick"), 0)
})

test("on returns an unsubscribe function", () => {
  const bus = new Emitter<AppEvents>()
  const ticks: number[] = []
  const off = bus.on("tick", (n) => ticks.push(n))
  bus.emit("tick", 1)
  off()
  off()
  bus.emit("tick", 2)
  assert.deepEqual(ticks, [1])
  assert.equal(bus.listenerCount("tick"), 0)
})

test("the same function registered twice runs twice and unsubscribes independently", () => {
  const bus = new Emitter<AppEvents>()
  const ticks: number[] = []
  const listener = (n: number) => ticks.push(n)
  const off1 = bus.on("tick", listener)
  bus.on("tick", listener)
  bus.emit("tick", 1)
  off1()
  bus.emit("tick", 2)
  assert.deepEqual(ticks, [1, 1, 2])
})

test("once runs at most once and can be cancelled", () => {
  const bus = new Emitter<AppEvents>()
  const ticks: number[] = []
  bus.once("tick", (n) => ticks.push(n))
  bus.emit("tick", 1)
  bus.emit("tick", 2)
  assert.deepEqual(ticks, [1])
  const off = bus.once("tick", (n) => ticks.push(n * 10))
  off()
  bus.emit("tick", 3)
  assert.deepEqual(ticks, [1])
  assert.equal(bus.listenerCount("tick"), 0)
})

test("a listener added during emit is not called by that emit", () => {
  const bus = new Emitter<AppEvents>()
  const ticks: string[] = []
  bus.on("tick", (n) => {
    ticks.push(`outer${n}`)
    bus.on("tick", (m) => ticks.push(`inner${m}`))
  })
  bus.emit("tick", 1)
  assert.deepEqual(ticks, ["outer1"])
  assert.equal(bus.listenerCount("tick"), 2)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  const bus = new Emitter<AppEvents>()
  // @ts-expect-error unknown event name
  bus.on("logn", () => {})
  // @ts-expect-error payload has the wrong shape
  bus.emit("login", { userId: 1 })
  // @ts-expect-error "crash" is not a logout reason
  bus.emit("logout", { userId: "u", reason: "crash" })
  // @ts-expect-error the listener's payload is typed: login has no `reason`
  bus.on("login", (p) => p.reason)
  // @ts-expect-error tick carries a number, not a string
  bus.once("tick", (n: string) => n)
  // @ts-expect-error listenerCount only accepts known events
  bus.listenerCount("nope")
}
