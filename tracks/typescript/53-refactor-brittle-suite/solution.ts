import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { Checkout, type PriceList } from "./impl.ts"

// A fake, not a mock: a real (tiny) price list. Tests never ask how often it was called.
const PRICES: Record<string, number> = { apple: 50, bread: 250, wine: 5000, cheese: 1005 }
const prices: PriceList = { priceOf: (sku) => PRICES[sku] }

function checkout(...scans: [string, number?][]): Checkout {
  const co = new Checkout(prices)
  for (const [sku, qty] of scans) co.scan(sku, qty)
  return co
}

describe("scan and receipt", () => {
  test("an empty cart totals zero", () => {
    assert.deepEqual(checkout().receipt(), { lines: [], subtotal: 0, discount: 0, total: 0 })
  })

  test("each line shows qty, unit price and line total", () => {
    assert.deepEqual(checkout(["bread", 2], ["apple"]).receipt().lines, [
      { sku: "bread", qty: 2, unitPrice: 250, lineTotal: 500 },
      { sku: "apple", qty: 1, unitPrice: 50, lineTotal: 50 },
    ])
  })

  test("re-scanning a SKU adds to its line and keeps the first-scanned order", () => {
    const lines = checkout(["apple"], ["bread"], ["apple", 2]).receipt().lines
    assert.deepEqual(lines.map((l) => [l.sku, l.qty]), [["apple", 3], ["bread", 1]])
  })

  test("quantity must be a positive integer", () => {
    for (const qty of [0, -1, 1.5]) {
      const co = checkout(["apple"])
      assert.throws(() => co.scan("bread", qty), RangeError, `qty ${qty}`)
      assert.deepEqual(co.receipt().lines.map((l) => l.sku), ["apple"], "the cart is unchanged")
    }
  })

  test("an unknown SKU is rejected and leaves the cart unchanged", () => {
    const co = checkout(["apple"])
    assert.throws(() => co.scan("caviar"), RangeError)
    assert.deepEqual(co.receipt().lines.map((l) => l.sku), ["apple"])
  })
})

describe("remove", () => {
  test("takes one item off a line", () => {
    const co = checkout(["apple", 3])
    co.remove("apple")
    assert.deepEqual(co.receipt().lines.map((l) => l.qty), [2])
  })

  test("drops the line when it reaches zero", () => {
    const co = checkout(["apple"], ["bread"])
    co.remove("apple")
    assert.deepEqual(co.receipt().lines.map((l) => l.sku), ["bread"])
  })

  test("throws for a SKU not in the cart", () => {
    assert.throws(() => checkout(["apple"]).remove("bread"), RangeError)
  })
})

describe("discount", () => {
  test("starts at exactly $100, not before", () => {
    const below = checkout(["wine"], ["bread", 19], ["apple", 4]).receipt()
    assert.deepEqual([below.subtotal, below.discount, below.total], [9950, 0, 9950])
    const exact = checkout(["wine", 2]).receipt()
    assert.deepEqual([exact.subtotal, exact.discount, exact.total], [10000, 1000, 9000])
  })

  test("is rounded down", () => {
    const r = checkout(["wine", 2], ["cheese"]).receipt() // 11_005 -> 1_100.5
    assert.deepEqual([r.subtotal, r.discount, r.total], [11005, 1100, 9905])
  })
})
