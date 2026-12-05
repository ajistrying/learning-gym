import { test } from "node:test"
import assert from "node:assert/strict"
import { deliveryDays, shippingCost } from "./exercise.ts"
import type { Shipment } from "./exercise.ts"

// Characterization table: these numbers were recorded from the legacy implementation.
// The refactor must not change any of them.
const cases: [Shipment, cost: number, days: number][] = [
  [{ method: "pickup" }, 0, 0],
  [{ method: "post", weightKg: 2, speed: "standard", zone: "domestic" }, 7, 3],
  [{ method: "post", weightKg: 2, speed: "express", zone: "domestic" }, 14, 1],
  [{ method: "post", weightKg: 1, speed: "standard", zone: "eu" }, 13.5, 5],
  [{ method: "post", weightKg: 0.5, speed: "express", zone: "world" }, 29.5, 8],
  [{ method: "post", weightKg: 0.1, speed: "standard", zone: "domestic" }, 4.15, 3],
  [{ method: "courier", weightKg: 3, zone: "domestic" }, 18, 1],
  [{ method: "courier", weightKg: 1.25, zone: "eu" }, 22.5, 2],
]

for (const [shipment, cost, days] of cases) {
  test(`pinned behaviour: ${JSON.stringify(shipment)}`, () => {
    assert.equal(shippingCost(shipment), cost)
    assert.equal(deliveryDays(shipment), days)
  })
}

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error the old positional-flags signature is gone
  shippingCost(2, "post", true, false, "")
  // @ts-expect-error a pickup has no weight
  shippingCost({ method: "pickup", weightKg: 2 })
  // @ts-expect-error couriers don't ship worldwide
  shippingCost({ method: "courier", weightKg: 1, zone: "world" })
  // @ts-expect-error couriers have no speed option: they are always fast
  deliveryDays({ method: "courier", weightKg: 1, zone: "eu", speed: "express" })
  // @ts-expect-error post needs a speed
  deliveryDays({ method: "post", weightKg: 1, zone: "eu" })
  // @ts-expect-error no such method
  shippingCost({ method: "drone", weightKg: 1 })
  // @ts-expect-error no such zone
  shippingCost({ method: "post", weightKg: 1, speed: "standard", zone: "moon" })
}
