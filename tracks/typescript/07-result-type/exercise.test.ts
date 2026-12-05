import { test } from "node:test"
import assert from "node:assert/strict"
import { andThen, err, map, ok, parseAge, signup, type AgeError, type Result } from "./exercise.ts"

test("ok and err build the two variants", () => {
  assert.deepEqual(ok(1), { ok: true, value: 1 })
  assert.deepEqual(err("bad"), { ok: false, error: "bad" })
})

test("map transforms a success and passes a failure through untouched", () => {
  assert.deepEqual(map(ok(2), (n) => n * 10), ok(20))
  const failed: Result<number, string> = err("bad")
  let called = false
  assert.deepEqual(map(failed, (n) => { called = true; return n }), err("bad"))
  assert.equal(called, false)
})

test("andThen chains a step that can itself fail", () => {
  const half = (n: number): Result<number, "odd"> => (n % 2 === 0 ? ok(n / 2) : err("odd"))
  assert.deepEqual(andThen(ok(8), half), ok(4))
  assert.deepEqual(andThen(ok(3), half), err("odd"))
  assert.deepEqual(andThen(err("earlier"), half), err("earlier"))
})

test("parseAge returns typed errors instead of throwing", () => {
  assert.deepEqual(parseAge(" 42 "), ok(42))
  assert.deepEqual(parseAge("0"), ok(0))
  assert.deepEqual(parseAge("abc"), err("not-a-number"))
  assert.deepEqual(parseAge("4.5"), err("not-a-number"))
  assert.deepEqual(parseAge(""), err("not-a-number"))
  assert.deepEqual(parseAge("-3"), err("negative"))
  assert.deepEqual(parseAge("151"), err("too-old"))
})

test("signup reports the first failure", () => {
  assert.deepEqual(signup({ name: " Ana ", age: "31" }), ok({ name: "Ana", age: 31, adult: true }))
  assert.deepEqual(signup({ name: "Bo", age: "12" }), ok({ name: "Bo", age: 12, adult: false }))
  assert.deepEqual(signup({ name: "  ", age: "x" }), err("empty-name"))
  assert.deepEqual(signup({ name: "Cy", age: "-1" }), err("negative"))
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  const r = parseAge("3")
  // @ts-expect-error you must check `ok` before reading `value`
  r.value
  if (!r.ok) {
    const e: AgeError = r.error // errors are a precise union, not `string`
    // @ts-expect-error a failure has no value
    r.value
    return e
  }
  const n: number = r.value
  const chained = andThen(ok(1), () => err("x" as const))
  if (!chained.ok) {
    const x: "x" = chained.error
    return x
  }
  return n
}
