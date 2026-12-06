// Write node:test tests for ./impl.ts (read impl.ts for the spec; don't edit it).
//
// Cover: both sides of every boundary, the coupon (when it applies, how it rounds, unknown codes),
// item validation, and how discount and shipping combine in Cart.total.
// `gym check` runs these tests against impl.ts (they must pass) and against planted buggy
// variants (each must make at least one test fail).
import { beforeEach, describe, test } from "node:test"
import assert from "node:assert/strict"
import { Cart, discountCents, shippingCents } from "./impl.ts"

describe("shippingCents", () => {
  test("small orders pay the flat fee", () => {
    assert.equal(shippingCents(1000), 499)
  })
})

// TODO: more tests. A table of { subtotal, expected } cases looped with for..of gives one test per row.
