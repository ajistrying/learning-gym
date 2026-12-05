import { test } from "node:test"
import assert from "node:assert/strict"
import { groupBy, pluck, Stack } from "./exercise.ts"

type User = { name: string; age: number; team: "red" | "blue" }
const users: User[] = [
  { name: "ana", age: 31, team: "red" },
  { name: "bo", age: 25, team: "blue" },
  { name: "cy", age: 40, team: "red" },
]

test("pluck returns the values of one key, typed", () => {
  const names: string[] = pluck(users, "name")
  const ages: number[] = pluck(users, "age")
  assert.deepEqual(names, ["ana", "bo", "cy"])
  assert.deepEqual(ages, [31, 25, 40])
})

test("groupBy keeps insertion order and the key type", () => {
  const byTeam: Map<"red" | "blue", User[]> = groupBy(users, (u) => u.team)
  assert.deepEqual([...byTeam.keys()], ["red", "blue"])
  assert.deepEqual(byTeam.get("red")?.map((u) => u.name), ["ana", "cy"])
  const byDecade = groupBy([3, 15, 17, 22], (n) => Math.floor(n / 10))
  assert.deepEqual(byDecade.get(1), [15, 17])
})

test("Stack is last-in first-out and empty-safe", () => {
  const s = new Stack<number>()
  assert.equal(s.size, 0)
  assert.equal(s.pop(), undefined)
  assert.equal(s.peek(), undefined)
  s.push(1)
  s.push(2)
  assert.equal(s.peek(), 2)
  assert.equal(s.size, 2)
  const top: number | undefined = s.pop()
  assert.equal(top, 2)
  assert.equal(s.size, 1)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error "email" is not a key of User
  pluck(users, "email")
  // @ts-expect-error ages are numbers, not strings
  const wrong: string[] = pluck(users, "age")
  // @ts-expect-error the key function receives a User, which has no `id`
  groupBy(users, (u) => u.id)
  const s = new Stack<string>()
  // @ts-expect-error a Stack<string> only takes strings
  s.push(42)
  // @ts-expect-error pop can return undefined on an empty stack
  const top: string = s.pop()
  return [wrong, top]
}
