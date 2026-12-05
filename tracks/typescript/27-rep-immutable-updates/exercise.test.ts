import { test } from "node:test"
import assert from "node:assert/strict"
import { addItem, applyCoupon, emptyCart, removeItem, setQuantity, totalCents } from "./exercise.ts"
import type { Cart } from "./exercise.ts"

const milk = { sku: "milk", name: "Milk 1L", priceCents: 129 }
const bread = { sku: "bread", name: "Sourdough", priceCents: 450 }

// Deep-freezes a value so any in-place mutation throws (ES modules run in strict mode).
function freeze<T>(value: T): T {
  if (typeof value === "object" && value !== null) {
    for (const v of Object.values(value)) freeze(v)
    Object.freeze(value)
  }
  return value
}

test("pinned: adding, merging, removing and totals", () => {
  let cart = addItem(emptyCart(), milk, 2)
  cart = addItem(cart, bread)
  cart = addItem(cart, milk)
  assert.deepEqual(cart.lines.map((l) => [l.sku, l.qty]), [["milk", 3], ["bread", 1]])
  assert.equal(totalCents(cart), 3 * 129 + 450)
  cart = removeItem(cart, "milk")
  assert.deepEqual(cart.lines.map((l) => l.sku), ["bread"])
  assert.equal(totalCents(applyCoupon(cart, "save10")), 405)
})

test("emptyCart() returns independent carts", () => {
  addItem(emptyCart(), milk)
  assert.deepEqual(emptyCart(), { lines: [], coupon: null })
})

test("updates never touch the cart they were given (undo keeps working)", () => {
  const before = freeze(addItem(addItem(emptyCart(), milk), bread))
  const snapshot = structuredClone(before)
  addItem(before, milk)
  addItem(before, { sku: "eggs", name: "Eggs", priceCents: 300 })
  removeItem(before, "bread")
  applyCoupon(before, "SAVE10")
  assert.deepEqual(before, snapshot)
})

test("unchanged lines are reused, not copied (cheap change detection for the UI)", () => {
  const cart = addItem(addItem(emptyCart(), milk), bread)
  const next = addItem(cart, milk)
  assert.notEqual(next, cart)
  assert.equal(next.lines[1], cart.lines[1])
})

test("new: setQuantity sets a line's quantity; 0 or less removes it", () => {
  const cart = freeze(addItem(addItem(emptyCart(), milk), bread))
  assert.deepEqual(setQuantity(cart, "milk", 5).lines.map((l) => [l.sku, l.qty]), [["milk", 5], ["bread", 1]])
  assert.deepEqual(setQuantity(cart, "milk", 0).lines.map((l) => l.sku), ["bread"])
  assert.deepEqual(setQuantity(cart, "nope", 2), cart)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(cart: Cart) {
  // @ts-expect-error lines is a readonly array
  cart.lines.push({ ...milk, qty: 1 })
  // @ts-expect-error a line's fields are readonly
  cart.lines[0]!.qty = 2
  // @ts-expect-error the coupon can only change through applyCoupon
  cart.coupon = "FREE"
}
