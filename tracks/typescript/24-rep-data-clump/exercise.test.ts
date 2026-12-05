import { test } from "node:test"
import assert from "node:assert/strict"
import { isAvailable, nights, overlaps, price, stay } from "./exercise.ts"

test("stay() is the one place dates are validated", () => {
  assert.deepEqual(stay("2026-03-01", "2026-03-04"), { checkIn: "2026-03-01", checkOut: "2026-03-04" })
  assert.throws(() => stay("2026-03-04", "2026-03-01"), RangeError)
  assert.throws(() => stay("2026-03-01", "2026-03-01"), RangeError)
  assert.throws(() => stay("someday", "2026-03-01"), RangeError)
})

test("pinned: nights and price (7+ nights get 10% off)", () => {
  assert.equal(nights(stay("2026-03-01", "2026-03-04")), 3)
  assert.equal(nights(stay("2026-03-28", "2026-04-02")), 5)
  assert.equal(price(stay("2026-03-01", "2026-03-04"), 100), 300)
  assert.equal(price(stay("2026-03-01", "2026-03-08"), 100), 630)
})

test("pinned: overlaps (check-out day is free for the next guest)", () => {
  const a = stay("2026-03-01", "2026-03-04")
  assert.equal(overlaps(a, stay("2026-03-03", "2026-03-05")), true)
  assert.equal(overlaps(a, stay("2026-03-04", "2026-03-06")), false)
  assert.equal(overlaps(a, stay("2026-02-20", "2026-03-10")), true)
  assert.equal(overlaps(stay("2026-02-20", "2026-03-01"), a), false)
})

test("new: isAvailable checks a request against existing bookings", () => {
  const booked = [stay("2026-03-01", "2026-03-04"), stay("2026-03-10", "2026-03-12")]
  assert.equal(isAvailable(stay("2026-03-04", "2026-03-10"), booked), true)
  assert.equal(isAvailable(stay("2026-03-05", "2026-03-11"), booked), false)
  assert.equal(isAvailable(stay("2026-03-05", "2026-03-11"), []), true)
})

test("structure: functions take a Stay, not loose date strings", () => {
  assert.equal(nights.length, 1)
  assert.equal(price.length, 2)
  assert.equal(overlaps.length, 2)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error the loose (checkIn, checkOut) signature is gone
  nights("2026-03-01", "2026-03-04")
  // @ts-expect-error overlaps takes two stays, not four strings
  overlaps("2026-03-01", "2026-03-04", "2026-03-03", "2026-03-05")
  const s = stay("2026-03-01", "2026-03-04")
  // @ts-expect-error a Stay is a value: it can't be changed after validation
  s.checkOut = "2026-02-01"
}
