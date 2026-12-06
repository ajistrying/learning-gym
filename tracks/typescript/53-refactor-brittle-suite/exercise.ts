/**
 * A real-world suite for Checkout (impl.ts). It passes today. A teammate refactored Checkout
 * (impl_refactored.ts: same behaviour, new internals) and this suite went red, even though nothing
 * a customer could notice changed. It also lets real bugs through.
 *
 * Rewrite it so it passes on impl.ts AND impl_refactored.ts and fails on each planted bug.
 * Test through the public behaviour: scan, remove, receipt, and the errors they throw.
 */
import { test, mock } from "node:test"
import assert from "node:assert/strict"
import { Checkout } from "./impl.ts"

function mockPrices() {
  const table: Record<string, number> = { apple: 50, bread: 250, wine: 9000 }
  return { priceOf: mock.fn((sku: string) => table[sku]) }
}

test("scan stores the line", () => {
  const co = new Checkout(mockPrices())
  co.scan("apple", 3)
  assert.deepEqual(co.lines, [{ sku: "apple", qty: 3 }])
})

test("scan looks the price up once per scan", () => {
  const prices = mockPrices()
  const co = new Checkout(prices)
  co.scan("apple")
  co.scan("apple")
  assert.equal(prices.priceOf.mock.callCount(), 2)
  assert.deepEqual(prices.priceOf.mock.calls.map((c) => c.arguments), [["apple"], ["apple"]])
})

test("receipt computes the subtotal, then the discount from it", () => {
  const co = new Checkout(mockPrices())
  const subtotal = mock.method(co, "computeSubtotal")
  const discount = mock.method(co, "computeDiscount")
  co.scan("wine", 2)
  co.receipt()
  assert.equal(subtotal.mock.callCount(), 1)
  assert.deepEqual(discount.mock.calls[0]?.arguments, [18000])
})

test("receipt total", () => {
  const co = new Checkout(mockPrices())
  co.scan("bread", 2)
  assert.equal(co.receipt().total, 500)
})

test("unknown SKU", () => {
  const co = new Checkout(mockPrices())
  assert.throws(() => co.scan("caviar"), { message: "Unknown SKU: caviar" })
})
