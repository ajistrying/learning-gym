import { beforeEach, describe, test } from "node:test"
import assert from "node:assert/strict"
import { Cart, discountCents, shippingCents } from "./impl.ts"

describe("shippingCents", () => {
  const cases = [
    { subtotal: 0, expected: 0, why: "an empty cart ships nothing" },
    { subtotal: 1, expected: 499, why: "the smallest order pays the fee" },
    { subtotal: 4999, expected: 499, why: "one cent short of free shipping pays the fee" },
    { subtotal: 5000, expected: 0, why: "exactly the threshold ships free" },
  ]
  for (const { subtotal, expected, why } of cases) {
    test(`${subtotal} -> ${expected}: ${why}`, () => {
      assert.equal(shippingCents(subtotal), expected)
    })
  }
})

describe("discountCents", () => {
  test("no code means no discount", () => {
    assert.equal(discountCents(10_000), 0)
  })

  const save10 = [
    { subtotal: 1999, expected: 0 },
    { subtotal: 2000, expected: 200 },
    { subtotal: 2009, expected: 200 }, // 200.9 rounds down
  ]
  for (const { subtotal, expected } of save10) {
    test(`SAVE10 on ${subtotal} takes off ${expected}`, () => {
      assert.equal(discountCents(subtotal, "SAVE10"), expected)
    })
  }

  test("unknown codes are rejected with the code in the message", () => {
    assert.throws(() => discountCents(5000, "SAVE20"), { message: /unknown coupon: SAVE20/ })
  })
})

describe("Cart", () => {
  let cart: Cart
  beforeEach(() => {
    cart = new Cart()
  })

  test("an empty cart costs nothing", () => {
    assert.equal(cart.total(), 0)
  })

  test("subtotal multiplies price by quantity", () => {
    cart.add({ sku: "a", priceCents: 250, qty: 3 })
    cart.add({ sku: "b", priceCents: 100, qty: 1 })
    assert.equal(cart.subtotal, 850)
  })

  for (const qty of [0, -1, 1.5]) {
    test(`rejects qty ${qty}`, () => {
      assert.throws(() => cart.add({ sku: "a", priceCents: 100, qty }), RangeError)
    })
  }

  test("rejects a negative price", () => {
    assert.throws(() => cart.add({ sku: "a", priceCents: -1, qty: 1 }), RangeError)
  })

  test("shipping is charged on the discounted subtotal", () => {
    cart.add({ sku: "a", priceCents: 5200, qty: 1 })
    assert.equal(cart.total(), 5200)
    assert.equal(cart.total("SAVE10"), 4680 + 499)
  })
})
