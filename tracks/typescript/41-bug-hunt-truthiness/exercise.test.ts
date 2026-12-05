import { test } from "node:test"
import assert from "node:assert/strict"
import { Cart, resolveOptions } from "./exercise.ts"

const mug = { sku: "mug", name: "Mug", unitPriceCents: 1200, quantity: 1 }
const cap = { sku: "cap", name: "Cap", unitPriceCents: 800, quantity: 2 }
const sticker = { sku: "sticker", name: "Free sticker", unitPriceCents: 0, quantity: 1 }

test("defaults and tax (already works)", () => {
  assert.deepEqual(resolveOptions(), { currencySymbol: "$", maxQuantity: 10, taxRatePercent: 0 })
  const cart = new Cart({ taxRatePercent: 10 })
  cart.add(mug)
  cart.add(cap)
  assert.equal(cart.receiptLine(), "Total: $30.80")
})

test("an item without a price is rejected (already works)", () => {
  const cart = new Cart()
  assert.throws(() => cart.add({ sku: "x", name: "X", quantity: 1 }), /x has no price/)
})

test("explicit empty symbol and zero max quantity are respected", () => {
  assert.deepEqual(resolveOptions({ currencySymbol: "", maxQuantity: 0 }), {
    currencySymbol: "",
    maxQuantity: 0,
    taxRatePercent: 0,
  })
  const cart = new Cart({ currencySymbol: "" })
  cart.add(mug)
  assert.equal(cart.receiptLine(), "Total: 12.00")
  const catalog = new Cart({ maxQuantity: 0 })
  assert.throws(() => catalog.add(mug), /at most 0 of mug/)
})

test("free items can be added", () => {
  const cart = new Cart()
  cart.add(mug)
  cart.add(sticker)
  assert.deepEqual(cart.items.map((i) => i.sku), ["mug", "sticker"])
  assert.equal(cart.subtotalCents(), 1200)
})

test("remove takes out exactly the named line", () => {
  const cart = new Cart()
  cart.add(mug)
  cart.add(cap)
  assert.equal(cart.remove("hat"), false)
  assert.deepEqual(cart.items.map((i) => i.sku), ["mug", "cap"])
  assert.equal(cart.remove("mug"), true)
  assert.deepEqual(cart.items.map((i) => i.sku), ["cap"])
})
