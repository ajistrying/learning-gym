import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { groupBy, mapValues, parseUser, pick } from "./exercise.ts"
import type { User } from "./exercise.ts"

type Team = "red" | "blue"
type Person = { name: string; team: Team; age: number }
const people: Person[] = [
  { name: "Ana", team: "red", age: 31 },
  { name: "Bo", team: "blue", age: 25 },
  { name: "Cy", team: "red", age: 40 },
]

test("groupBy groups by the key function, keeping order", () => {
  assert.deepEqual(groupBy(people, (p) => p.team), {
    red: [people[0], people[2]],
    blue: [people[1]],
  })
  assert.deepEqual(groupBy([1, 2, 3, 4], (n) => (n % 2 === 0 ? "even" : "odd")), { odd: [1, 3], even: [2, 4] })
})

test("pick copies only the requested keys", () => {
  assert.deepEqual(pick({ a: 1, b: "two", c: true }, ["a", "c"]), { a: 1, c: true })
})

test("mapValues transforms every value and passes the key", () => {
  assert.deepEqual(mapValues({ x: 1, y: 2 }, (v, k) => `${String(k)}=${v * 10}`), { x: "x=10", y: "y=20" })
})

test("parseUser fills defaults", () => {
  assert.deepEqual(parseUser('{"id": 7, "name": "Ana"}'), { id: 7, name: "Ana", email: null, tags: [] })
  assert.deepEqual(parseUser('{"id": 8, "name": "Bo", "email": "bo@x.io", "tags": ["admin"]}'), {
    id: 8, name: "Bo", email: "bo@x.io", tags: ["admin"],
  })
})

test("parseUser rejects data that doesn't match User (the legacy code let it through)", () => {
  for (const bad of ['"just a string"', "null", '{"id": "7", "name": "Ana"}', '{"id": 7}', '{"id": 7, "name": "A", "email": 5}', '{"id": 7, "name": "A", "tags": [1]}']) {
    assert.throws(() => parseUser(bad), TypeError, bad)
  }
})

test("no `any` left in exercise.ts", () => {
  const code = readFileSync("exercise.ts", "utf8").replace(/\/\/.*$/gm, "")
  assert.doesNotMatch(code, /\bany\b/)
})

// Exact type equality (any is NOT equal to anything else).
type Equal<A, B> = (<X>() => X extends A ? 1 : 2) extends <X>() => X extends B ? 1 : 2 ? true : false
type Expect<T extends true> = T

// Type-level tests: checked by tsc, never run. Each Expect must hold; each marked line must NOT compile.
export function typeTests() {
  const byTeam = groupBy(people, (p) => p.team)
  type _groupBy = Expect<Equal<typeof byTeam, Partial<Record<Team, Person[]>>>>
  const picked = pick(people[0]!, ["name", "age"])
  type _pick = Expect<Equal<typeof picked, Pick<Person, "name" | "age">>>
  const mapped = mapValues({ a: 1, b: 2 }, (n) => n > 1)
  type _mapValues = Expect<Equal<typeof mapped, { a: boolean; b: boolean }>>
  const user = parseUser("{}")
  type _parseUser = Expect<Equal<typeof user, User>>

  // @ts-expect-error "salary" is not a key of Person
  pick(people[0]!, ["name", "salary"])
  // @ts-expect-error the key function receives a Person, which has no `department`
  groupBy(people, (p) => p.department)
  // @ts-expect-error mapValues' callback gets the value type (number), not string
  mapValues({ a: 1 }, (s: string) => s)
  // @ts-expect-error parseUser takes JSON text
  parseUser({ id: 1 })
  // @ts-expect-error a group may be missing, so it must be checked before use
  byTeam.red.length
}
