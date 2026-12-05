import { test } from "node:test"
import assert from "node:assert/strict"
import { compose, createDispatcher, handle, lowStockAlerts, parseCommand } from "./exercise.ts"
import type { Command, Dispatch, Middleware } from "./exercise.ts"
import { ok, parseQuantity, parseSku } from "./domain.ts"
import type { Result } from "./domain.ts"
import { InMemoryInventoryRepository } from "./repository.ts"
import { InventoryService } from "./service.ts"
import type { Notifier } from "./service.ts"

function unwrap<T, E>(result: Result<T, E>): T {
  if (!result.ok) throw new Error(`expected ok, got ${JSON.stringify(result.error)}`)
  return result.value
}
const A = unwrap(parseSku("AAA-0001"))
const q = (n: number) => unwrap(parseQuantity(n))

function setup() {
  const repo = new InMemoryInventoryRepository()
  const sent: string[] = []
  const notifier: Notifier = { notify: async (m) => void sent.push(m) }
  let n = 0
  const service = new InventoryService({
    repo, notifier, clock: { now: () => new Date("2026-05-01T09:00:00Z") }, ids: { next: () => `ev-${++n}` },
  })
  return { repo, sent, notifier, service }
}

test("parseCommand turns valid input into typed commands", () => {
  assert.deepEqual(parseCommand({ type: "register", sku: " aaa-0001", name: "Widget", reorderLevel: 5 }), {
    ok: true, value: { type: "register", sku: "AAA-0001", name: "Widget", reorderLevel: 5 },
  })
  assert.deepEqual(parseCommand({ type: "receive", sku: "AAA-0001", qty: 10 }), {
    ok: true, value: { type: "receive", sku: "AAA-0001", qty: 10 },
  })
  assert.deepEqual(parseCommand({ type: "ship", sku: "AAA-0001", qty: 2, orderId: "o-1" }), {
    ok: true, value: { type: "ship", sku: "AAA-0001", qty: 2, orderId: "o-1" },
  })
  assert.deepEqual(parseCommand({ type: "adjust", sku: "AAA-0001", delta: -3, reason: "damaged" }), {
    ok: true, value: { type: "adjust", sku: "AAA-0001", delta: -3, reason: "damaged" },
  })
  assert.deepEqual(parseCommand({ type: "stock", sku: "AAA-0001", extra: "ignored" }), {
    ok: true, value: { type: "stock", sku: "AAA-0001" },
  })
})

test("parseCommand rejects malformed input with invalid-command", () => {
  const malformed: unknown[] = [
    null, "ship", 42, [], {},
    { type: "fly", sku: "AAA-0001" },
    { type: "stock" },
    { type: "stock", sku: 7 },
    { type: "register", sku: "AAA-0001", name: "  ", reorderLevel: 1 },
    { type: "register", sku: "AAA-0001", name: "W" },
    { type: "receive", sku: "AAA-0001", qty: "3" },
    { type: "ship", sku: "AAA-0001", qty: 1 },
    { type: "adjust", sku: "AAA-0001", delta: 1.5, reason: "x" },
    { type: "adjust", sku: "AAA-0001", delta: 1 },
  ]
  for (const input of malformed) {
    const result = parseCommand(input)
    assert.equal(result.ok, false, JSON.stringify(input))
    if (!result.ok) assert.equal(result.error.kind, "invalid-command", JSON.stringify(input))
  }
})

test("parseCommand passes on domain parse errors", () => {
  assert.deepEqual(parseCommand({ type: "stock", sku: "nope" }), { ok: false, error: { kind: "invalid-sku", input: "nope" } })
  assert.deepEqual(parseCommand({ type: "receive", sku: "AAA-0001", qty: -2 }), {
    ok: false, error: { kind: "invalid-quantity", input: -2 },
  })
})

test("createDispatcher routes each command to the service", async () => {
  const { service, sent } = setup()
  const dispatch = createDispatcher(service)
  assert.deepEqual(await dispatch({ type: "register", sku: A, name: "Widget", reorderLevel: q(5) }), {
    ok: true, value: { sku: A, name: "Widget", reorderLevel: 5 },
  })
  assert.deepEqual(await dispatch({ type: "receive", sku: A, qty: q(10) }), ok(10))
  assert.deepEqual(await dispatch({ type: "ship", sku: A, qty: q(3), orderId: "o-1" }), ok(7))
  assert.deepEqual(await dispatch({ type: "adjust", sku: A, delta: -1, reason: "damaged" }), ok(6))
  assert.deepEqual(await dispatch({ type: "stock", sku: A }), ok(6))
  assert.deepEqual(sent, ["Shipped 3 x AAA-0001 for order o-1"])
})

test("compose: the first middleware is the outermost", async () => {
  const log: string[] = []
  const tag = (name: string): Middleware => (next) => async (cmd) => {
    log.push(`${name}>`)
    const out = await next(cmd)
    log.push(`<${name}`)
    return out
  }
  const inner: Dispatch = async () => {
    log.push("dispatch")
    return ok(q(0))
  }
  await compose(inner, tag("a"), tag("b"))({ type: "stock", sku: A })
  assert.deepEqual(log, ["a>", "b>", "dispatch", "<b", "<a"])
  assert.equal(compose(inner), inner)
})

test("lowStockAlerts is independent of the service: it works around any Dispatch", async () => {
  const { repo, sent, notifier } = setup()
  await repo.saveProduct({ sku: A, name: "Widget", reorderLevel: q(5) })
  const fake: Dispatch = async () => ok(q(5))
  const dispatch = lowStockAlerts(repo, notifier)(fake)
  await dispatch({ type: "receive", sku: A, qty: q(1) })
  assert.deepEqual(sent, [], "receiving never alerts")
  await dispatch({ type: "ship", sku: A, qty: q(1), orderId: "o-1" })
  await dispatch({ type: "adjust", sku: A, delta: -1, reason: "lost" })
  assert.deepEqual(sent, [
    "Low stock: AAA-0001 has 5 left (reorder level 5)",
    "Low stock: AAA-0001 has 5 left (reorder level 5)",
  ])
})

test("lowStockAlerts stays quiet above the reorder level and on failures", async () => {
  const { repo, sent, notifier } = setup()
  await repo.saveProduct({ sku: A, name: "Widget", reorderLevel: q(5) })
  const above = lowStockAlerts(repo, notifier)(async () => ok(q(6)))
  await above({ type: "ship", sku: A, qty: q(1), orderId: "o-1" })
  const failing = lowStockAlerts(repo, notifier)(async () => ({ ok: false, error: { kind: "unknown-product", sku: A } }))
  await failing({ type: "ship", sku: A, qty: q(1), orderId: "o-1" })
  assert.deepEqual(sent, [])
})

test("end to end: handle parses, dispatches through middleware, and alerts", async () => {
  const { repo, sent, notifier, service } = setup()
  const app = compose(createDispatcher(service), lowStockAlerts(repo, notifier))
  assert.equal((await handle({ type: "register", sku: "aaa-0001", name: "Widget", reorderLevel: 5 }, app)).ok, true)
  assert.deepEqual(await handle({ type: "receive", sku: "AAA-0001", qty: 10 }, app), ok(10))
  assert.deepEqual(await handle({ type: "ship", sku: "AAA-0001", qty: 6, orderId: "o-9" }, app), ok(4))
  assert.deepEqual(await handle({ type: "ship", sku: "AAA-0001", qty: 9, orderId: "o-10" }, app), {
    ok: false, error: { kind: "insufficient-stock", sku: A, requested: 9, available: 4 },
  })
  assert.deepEqual(await handle({ type: "teleport" }, app), {
    ok: false, error: { kind: "invalid-command", reason: "unknown command type: teleport" },
  })
  assert.deepEqual(sent, ["Shipped 6 x AAA-0001 for order o-9", "Low stock: AAA-0001 has 4 left (reorder level 5)"])
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(command: Command, input: unknown) {
  const parsed = parseCommand(input)
  if (parsed.ok && parsed.value.type === "ship") parsed.value.orderId
  // @ts-expect-error only ship commands have an orderId: narrow first
  if (parsed.ok) parsed.value.orderId
  // @ts-expect-error a ship command needs an orderId
  const ship: Command = { type: "ship", sku: A, qty: q(1) }
  // @ts-expect-error commands carry parsed values, not raw strings
  const stock: Command = { type: "stock", sku: "AAA-0001" }
  // @ts-expect-error a middleware must return a Dispatch producing an Outcome
  const broken: Middleware = (next) => async (cmd) => cmd
  return [command, ship, stock, broken]
}
