import { test } from "node:test"
import assert from "node:assert/strict"
import { applyEvent, parseQuantity, parseSku, stockLevel } from "./exercise.ts"
import type { Quantity, Result, Sku, StockEvent } from "./exercise.ts"

function unwrap<T, E>(result: Result<T, E>): T {
  if (!result.ok) throw new Error(`expected ok, got ${JSON.stringify(result.error)}`)
  return result.value
}

const at = new Date("2026-05-01T09:00:00Z")
const sku = unwrap(parseSku("ABC-0001"))
const q = (n: number) => unwrap(parseQuantity(n))

test("parseSku normalises and validates", () => {
  assert.deepEqual(parseSku("  abc-1234 "), { ok: true, value: "ABC-1234" })
  for (const bad of ["", "AB-1234", "ABC-123", "ABC-12345", "ABC1234", "A1C-1234"]) {
    assert.deepEqual(parseSku(bad), { ok: false, error: { kind: "invalid-sku", input: bad } }, bad)
  }
})

test("parseQuantity accepts whole numbers >= 0", () => {
  assert.deepEqual(parseQuantity(0), { ok: true, value: 0 })
  assert.deepEqual(parseQuantity(12), { ok: true, value: 12 })
  for (const bad of [-1, 1.5, Number.NaN, Number.POSITIVE_INFINITY]) {
    assert.deepEqual(parseQuantity(bad), { ok: false, error: { kind: "invalid-quantity", input: bad } }, String(bad))
  }
})

test("applyEvent: received adds, shipped subtracts, adjusted applies a signed delta", () => {
  assert.deepEqual(applyEvent(q(5), { type: "received", id: "e1", sku, at, qty: q(3) }), { ok: true, value: 8 })
  assert.deepEqual(applyEvent(q(5), { type: "shipped", id: "e2", sku, at, qty: q(5), orderId: "o1" }), { ok: true, value: 0 })
  assert.deepEqual(applyEvent(q(5), { type: "adjusted", id: "e3", sku, at, delta: -2, reason: "damaged" }), { ok: true, value: 3 })
})

test("applyEvent refuses to go below zero", () => {
  assert.deepEqual(applyEvent(q(2), { type: "shipped", id: "e1", sku, at, qty: q(3), orderId: "o1" }), {
    ok: false, error: { kind: "insufficient-stock", sku: "ABC-0001", requested: 3, available: 2 },
  })
  assert.deepEqual(applyEvent(q(1), { type: "adjusted", id: "e2", sku, at, delta: -4, reason: "lost" }), {
    ok: false, error: { kind: "insufficient-stock", sku: "ABC-0001", requested: 4, available: 1 },
  })
})

test("stockLevel folds events from zero and stops at the first error", () => {
  const events: StockEvent[] = [
    { type: "received", id: "e1", sku, at, qty: q(10) },
    { type: "shipped", id: "e2", sku, at, qty: q(4), orderId: "o1" },
    { type: "adjusted", id: "e3", sku, at, delta: 1, reason: "found one" },
  ]
  assert.deepEqual(stockLevel([]), { ok: true, value: 0 })
  assert.deepEqual(stockLevel(events), { ok: true, value: 7 })
  const overdrawn: StockEvent[] = [...events, { type: "shipped", id: "e4", sku, at, qty: q(8), orderId: "o2" }, ...events]
  assert.deepEqual(stockLevel(overdrawn), {
    ok: false, error: { kind: "insufficient-stock", sku: "ABC-0001", requested: 8, available: 7 },
  })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(sku: Sku, qty: Quantity) {
  // @ts-expect-error a plain string is not a Sku: go through parseSku
  const s: Sku = "ABC-1234"
  // @ts-expect-error a plain number is not a Quantity
  applyEvent(5, { type: "received", id: "e", sku, at: new Date(), qty })
  // @ts-expect-error a shipment needs an orderId
  const shipped: StockEvent = { type: "shipped", id: "e", sku, at: new Date(), qty }
  // @ts-expect-error a received event has qty, not delta
  const received: StockEvent = { type: "received", id: "e", sku, at: new Date(), delta: 3 }
  // @ts-expect-error a SKU and a quantity can't be swapped
  const swapped: StockEvent = { type: "received", id: "e", sku: qty, at: new Date(), qty: sku }
  return [s, shipped, received, swapped]
}
