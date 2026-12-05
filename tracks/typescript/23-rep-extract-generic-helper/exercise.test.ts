import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { topBy, topCustomersBySpend, topProductsByUnits, topRegionsByRevenue, topSellersByOrders } from "./exercise.ts"
import type { Order } from "./exercise.ts"

const o = (customer: string, product: string, region: string, seller: string, units: number, unitPrice: number): Order =>
  ({ customer, product, region, seller, units, unitPrice })
const orders: Order[] = [
  o("acme", "widget", "eu", "sam", 10, 2),
  o("globex", "gadget", "us", "kim", 1, 50),
  o("acme", "gadget", "us", "sam", 2, 50),
  o("initech", "widget", "eu", "kim", 30, 2),
  o("globex", "widget", "apac", "sam", 5, 2),
]

test("pinned: customers by spend (ties broken alphabetically)", () => {
  assert.deepEqual(topCustomersBySpend(orders, 3), [["acme", 120], ["globex", 60], ["initech", 60]])
  assert.deepEqual(topCustomersBySpend(orders, 1), [["acme", 120]])
})

test("pinned: products by units", () => {
  assert.deepEqual(topProductsByUnits(orders, 5), [["widget", 45], ["gadget", 3]])
})

test("pinned: regions by revenue", () => {
  assert.deepEqual(topRegionsByRevenue(orders, 2), [["us", 150], ["eu", 80]])
  assert.deepEqual(topRegionsByRevenue([], 2), [])
})

test("topBy works on anything, not just orders", () => {
  const words = ["b", "a", "b", "c", "a", "b"]
  assert.deepEqual(topBy(words, (w) => w, () => 1, 2), [["b", 3], ["a", 2]])
})

test("new report: sellers by number of orders", () => {
  assert.deepEqual(topSellersByOrders(orders, 2), [["sam", 3], ["kim", 2]])
})

test("structure: the total-sort-slice logic exists once", () => {
  const code = readFileSync("exercise.ts", "utf8").replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, "")
  assert.equal(code.match(/\.sort\(/g)?.length ?? 0, 1, "`.sort(` should appear exactly once")
  assert.ok((code.match(/new Map\b/g)?.length ?? 0) <= 1, "`new Map` should appear at most once")
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error keyOf receives the item type (Order), which has no `country`
  topBy(orders, (x) => x.country, () => 1, 3)
  // @ts-expect-error valueOf must return a number
  topBy(orders, (x) => x.region, (x) => x.customer, 3)
}
