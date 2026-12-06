/**
 * Write property-based tests for formatCents / parseCents (read impl.ts for the spec).
 *
 * Aim for three kinds of property, plus a few example tests for the cases a property can't reach:
 *   - round trip:  parsing what you formatted gives back the number
 *   - oracle:      formatCents agrees with a trusted implementation (Intl.NumberFormat)
 *   - invariant:   bad input is always rejected
 *
 * Run `gym check`: your tests must pass on impl.ts AND fail on each planted buggy variant.
 * The grader fixes fast-check's seed, so a run is repeatable.
 */
import { test } from "node:test"
import assert from "node:assert/strict"
import fc from "fast-check"
import { formatCents, parseCents } from "./impl.ts"

test("formats a typical amount", () => {
  assert.equal(formatCents(123456), "$1,234.56")
})

test("every formatted amount starts with a dollar sign or a minus", () => {
  fc.assert(
    fc.property(fc.integer(), (n) => {
      assert.match(formatCents(n), /^-?\$/)
    }),
  )
})

// TODO: a round-trip property, an oracle property, and properties/examples for rejected input.
