import { test } from "node:test"
import assert from "node:assert/strict"
import { assertString, isRecord, ParseError, parseUser, parseUsers, type User } from "./exercise.ts"

const fails = (input: unknown, field: string) =>
  assert.throws(() => parseUser(input), (e: unknown) => e instanceof ParseError && e.message.startsWith(field + ":"))

test("isRecord accepts plain objects only", () => {
  assert.equal(isRecord({ a: 1 }), true)
  assert.equal(isRecord(null), false)
  assert.equal(isRecord([1]), false)
  assert.equal(isRecord("x"), false)
})

test("assertString throws a ParseError naming the field", () => {
  assert.doesNotThrow(() => assertString("ok", "name"))
  assert.throws(() => assertString(3, "name"), { name: "ParseError", message: "name: expected string" })
})

test("parseUser returns a typed User from valid input", () => {
  assert.deepEqual(parseUser({ id: 1, name: " Ana ", tags: ["a", "b"] }), { id: 1, name: "Ana", tags: ["a", "b"] })
  assert.deepEqual(parseUser({ id: 2, name: "Bo", tags: [], nickname: "b" }), { id: 2, name: "Bo", tags: [], nickname: "b" })
})

test("parseUser drops unknown fields", () => {
  assert.deepEqual(parseUser({ id: 1, name: "Ana", tags: [], admin: true }), { id: 1, name: "Ana", tags: [] })
})

test("parseUser rejects bad input with a ParseError naming the first bad field", () => {
  fails(null, "user")
  fails([], "user")
  fails({ name: "Ana", tags: [] }, "id")
  fails({ id: "1", name: "Ana", tags: [] }, "id")
  fails({ id: 1.5, name: "Ana", tags: [] }, "id")
  fails({ id: 0, name: "Ana", tags: [] }, "id")
  fails({ id: 1, name: 7, tags: [] }, "name")
  fails({ id: 1, name: "   ", tags: [] }, "name")
  fails({ id: 1, name: "Ana", tags: "a,b" }, "tags")
  fails({ id: 1, name: "Ana", tags: ["a", 2] }, "tags[1]")
  fails({ id: 1, name: "Ana", tags: [], nickname: 5 }, "nickname")
})

test("parseUsers parses a JSON array of users", () => {
  assert.deepEqual(parseUsers('[{"id": 1, "name": "Ana", "tags": []}]'), [{ id: 1, name: "Ana", tags: [] }])
  assert.throws(() => parseUsers("{not json"), ParseError)
  assert.throws(() => parseUsers('{"id": 1}'), ParseError)
  assert.throws(() => parseUsers('[{"id": 1}]'), ParseError)
})

// Type-level tests: checked by tsc, never run.
export function typeTests(raw: unknown) {
  // assertString must narrow `raw` for the rest of the scope
  assertString(raw, "raw")
  const s: string = raw
  // @ts-expect-error parseUser returns a User, not `any`
  parseUser({}).age
  const u: User = parseUser({})
  // @ts-expect-error nickname is optional, so it may be undefined
  const nick: string = u.nickname
  return [s, nick]
}
