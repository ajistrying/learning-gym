import { test } from "node:test"
import assert from "node:assert/strict"
import { findOrdersFor, orderId, parseEmail, userId, type Email, type Order, type UserId } from "./exercise.ts"

test("userId and orderId check their prefix", () => {
  assert.equal(userId("u_42"), "u_42")
  assert.equal(orderId("o_7"), "o_7")
  assert.throws(() => userId("o_7"))
  assert.throws(() => userId("u_"))
  assert.throws(() => orderId("42"))
})

test("a branded value is still a string at runtime", () => {
  const id = userId("u_1")
  assert.equal(typeof id, "string")
  assert.equal(id.toUpperCase(), "U_1")
})

test("parseEmail normalises or rejects", () => {
  assert.equal(parseEmail("  Ana@Example.COM "), "ana@example.com")
  assert.equal(parseEmail("not-an-email"), undefined)
  assert.equal(parseEmail("a@b@c"), undefined)
  assert.equal(parseEmail("@b"), undefined)
  assert.equal(parseEmail("a b@c"), undefined)
})

test("findOrdersFor filters by customer", () => {
  const ana = userId("u_ana")
  const orders: Order[] = [
    { id: orderId("o_1"), customer: ana, total: 10 },
    { id: orderId("o_2"), customer: userId("u_bo"), total: 20 },
    { id: orderId("o_3"), customer: ana, total: 30 },
  ]
  assert.deepEqual(findOrdersFor(ana, orders).map((o) => o.total), [10, 30])
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(orders: Order[]) {
  const order = orders[0]!
  // @ts-expect-error an OrderId is not a UserId
  findOrdersFor(order.id, orders)
  // @ts-expect-error a raw string must go through userId() first
  findOrdersFor("u_1", orders)
  // @ts-expect-error a raw string is not an Email
  const email: Email = "a@b.c"
  const maybe = parseEmail("a@b.c")
  // @ts-expect-error parseEmail can fail, so check for undefined first
  const sure: Email = maybe
  // @ts-expect-error a UserId is not an OrderId
  const mixed: Order = { id: userId("u_1"), customer: userId("u_2"), total: 1 }
  const asString: string = order.customer // brands still work anywhere a string does
  const id: UserId = order.customer
  return [email, sure, mixed, asString, id]
}
