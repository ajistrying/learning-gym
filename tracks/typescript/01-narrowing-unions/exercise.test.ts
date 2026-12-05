import { test } from "node:test"
import assert from "node:assert/strict"
import { area, formatValue, lengthOf } from "./exercise.ts"

test("formatValue handles every member of the union", () => {
  assert.equal(formatValue(3), "3.00")
  assert.equal(formatValue(2.456), "2.46")
  assert.equal(formatValue(new Date("2026-01-31T12:00:00Z")), "2026-01-31")
  assert.equal(formatValue(["a", "b"]), "a, b")
  assert.equal(formatValue("plain"), "plain")
})

test("area narrows object shapes with `in`", () => {
  assert.equal(area({ width: 2, height: 3 }), 6)
  assert.ok(Math.abs(area({ radius: 1 }) - Math.PI) < 1e-9)
})

test("lengthOf narrows unknown safely", () => {
  assert.equal(lengthOf("abc"), 3)
  assert.equal(lengthOf([1, 2]), 2)
  assert.equal(lengthOf(42), 0)
  assert.equal(lengthOf(null), 0)
  assert.equal(lengthOf({ length: 5 }), 0)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error booleans are not part of Value
  formatValue(true)
  // @ts-expect-error a shape needs radius or width+height
  area({ side: 2 })
}
