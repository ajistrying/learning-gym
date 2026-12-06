import { test } from "node:test"
import assert from "node:assert/strict"
import fc from "fast-check"
import { formatCents, parseCents } from "./impl.ts"

const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" })

test("examples from the spec", () => {
  assert.equal(formatCents(123456), "$1,234.56")
  assert.equal(formatCents(-5), "-$0.05")
  assert.equal(formatCents(0), "$0.00")
  assert.equal(parseCents("-$1,234.56"), -123456)
})

test("round trip: parseCents(formatCents(n)) === n", () => {
  // fc.integer() leans towards small values and the int32 limits, so -99..99 and $1,000,000+ both show up
  fc.assert(fc.property(fc.integer(), (n) => parseCents(formatCents(n)) === n))
  fc.assert(fc.property(fc.maxSafeInteger(), (n) => parseCents(formatCents(n)) === n))
})

test("oracle: formatCents agrees with Intl.NumberFormat", () => {
  fc.assert(
    fc.property(fc.integer({ min: -1e12, max: 1e12 }), (n) => {
      assert.equal(formatCents(n), usd.format(n / 100))
    }),
  )
})

test("invariant: anything that isn't a safe integer is rejected", () => {
  const notWhole = fc.oneof(fc.double().filter((x) => !Number.isSafeInteger(x)), fc.constant(2 ** 53))
  fc.assert(
    fc.property(notWhole, (x) => {
      assert.throws(() => formatCents(x), RangeError)
    }),
  )
})

test("parseCents only accepts the canonical format", () => {
  // Strip the commas from a big formatted amount: same digits, non-canonical spelling.
  fc.assert(
    fc.property(fc.integer({ min: 100_000, max: 1e12 }), (n) => {
      assert.throws(() => parseCents(formatCents(n).replaceAll(",", "")), RangeError)
    }),
  )
  for (const bad of ["$1.5", "1.50", "$ 1.50", "$1.505", ""]) {
    assert.throws(() => parseCents(bad), RangeError, bad)
  }
})
