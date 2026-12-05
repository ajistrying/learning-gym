import { test } from "node:test"
import assert from "node:assert/strict"
import { addItem, cancel, describe, newOrder, pay, place, ship } from "./exercise.ts"
import type { Cancelled, Draft, Order, Paid, Placed, Shipped } from "./exercise.ts"

const at = new Date("2026-03-01T10:00:00Z")

test("the happy path: draft -> placed -> paid -> shipped", () => {
  const draft = addItem(addItem(newOrder(), "book"), "pen")
  assert.deepEqual(draft, { status: "draft", items: ["book", "pen"] })
  const placed = place(draft, at)
  assert.deepEqual(placed, { status: "placed", items: ["book", "pen"], placedAt: at })
  const paid = pay(placed, "pay_1")
  assert.deepEqual(paid, { status: "paid", items: ["book", "pen"], placedAt: at, paymentId: "pay_1" })
  const shipped = ship(paid, "TRK9")
  assert.deepEqual(shipped, {
    status: "shipped", items: ["book", "pen"], placedAt: at, paymentId: "pay_1", trackingNo: "TRK9",
  })
})

test("transitions never mutate their input", () => {
  const empty = newOrder()
  const one = addItem(empty, "book")
  assert.deepEqual(empty.items, [])
  const placed = place(one, at)
  pay(placed, "pay_1")
  assert.equal(placed.status, "placed")
  assert.equal("paymentId" in placed, false)
})

test("an empty draft cannot be placed", () => {
  assert.throws(() => place(newOrder(), at), Error)
})

test("drafts and placed orders can be cancelled, keeping their items", () => {
  const draft = addItem(newOrder(), "book")
  assert.deepEqual(cancel(draft, "changed my mind"), { status: "cancelled", items: ["book"], reason: "changed my mind" })
  assert.deepEqual(cancel(place(draft, at), "too slow"), { status: "cancelled", items: ["book"], reason: "too slow" })
})

test("describe handles every state", () => {
  const draft = addItem(addItem(newOrder(), "book"), "pen")
  const placed = place(draft, at)
  const paid = pay(placed, "pay_1")
  const orders: Order[] = [draft, placed, paid, ship(paid, "TRK9"), cancel(draft, "changed my mind")]
  assert.deepEqual(orders.map(describe), [
    "draft (2 items)", "placed 2026-03-01 (2 items)", "paid pay_1", "shipped TRK9", "cancelled: changed my mind",
  ])
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(draft: Draft, placed: Placed, paid: Paid, shipped: Shipped, cancelled: Cancelled) {
  // @ts-expect-error can't ship an order that isn't paid
  ship(placed, "TRK")
  // @ts-expect-error can't pay for a draft
  pay(draft, "pay_1")
  // @ts-expect-error a paid order can't be cancelled (it would need a refund)
  cancel(paid, "oops")
  // @ts-expect-error items can only be added to drafts
  addItem(shipped, "pen")
  // @ts-expect-error a paid order must have a paymentId
  const bad: Paid = { status: "paid", items: [], placedAt: new Date() }
  // @ts-expect-error a draft has no tracking number
  draft.trackingNo
  // @ts-expect-error items are read-only: transitions return new orders
  cancelled.items.push("x")
  return bad
}
