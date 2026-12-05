import { test } from "node:test"
import assert from "node:assert/strict"
import { cheapestMethod, freeOver, shipping, shippingCost, type Order, type ShippingMethod, type ShippingStrategy } from "./exercise.ts"

const light: Order = { subtotal: 2000, weightKg: 1 }
const heavy: Order = { subtotal: 2000, weightKg: 5 }

test("each strategy is a plain function", () => {
  assert.equal(shipping.standard(light), 600)
  assert.equal(shipping.express(light), 1700)
  assert.equal(shipping.pickup(heavy), 800)
})

test("shippingCost looks the strategy up by name", () => {
  assert.equal(shippingCost(heavy, "standard"), 1000)
  assert.equal(shippingCost(heavy, "express"), 2500)
  assert.equal(shippingCost(heavy, "pickup"), 800)
})

test("cheapestMethod compares every strategy; ties go to the first listed", () => {
  assert.equal(cheapestMethod(light), "standard")
  assert.equal(cheapestMethod(heavy), "pickup")
  assert.equal(cheapestMethod({ subtotal: 0, weightKg: 3 }), "standard") // 800 vs 800
})

test("freeOver wraps any strategy with a free-shipping threshold", () => {
  const promo: ShippingStrategy = freeOver(5000, shipping.express)
  assert.equal(promo({ subtotal: 4999, weightKg: 1 }), 1700)
  assert.equal(promo({ subtotal: 5000, weightKg: 1 }), 0)
  const stacked = freeOver(10000, freeOver(5000, shipping.standard))
  assert.equal(stacked({ subtotal: 6000, weightKg: 2 }), 0)
})

test("adding a strategy is one new entry, no other edits", () => {
  const withDrone = { ...shipping, drone: (_order) => 300 } satisfies Record<string, ShippingStrategy>
  assert.equal(withDrone.drone(light), 300)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(order: Order) {
  // @ts-expect-error unknown methods don't compile any more
  shippingCost(order, "teleport")
  // @ts-expect-error ShippingMethod is derived from the record's keys, not `string`
  const m: ShippingMethod = "teleport"
  const best: "standard" | "express" | "pickup" = cheapestMethod(order)
  // @ts-expect-error freeOver needs a strategy function, not a method name
  freeOver(5000, "standard")
  return [m, best]
}
