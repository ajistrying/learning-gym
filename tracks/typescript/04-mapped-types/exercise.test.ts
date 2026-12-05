import { test } from "node:test"
import assert from "node:assert/strict"
import { toPreview, updateUser, validate, type User, type UserPatch, type Validators } from "./exercise.ts"

const ana: User = { id: "u1", name: "Ana", email: "ana@example.com", age: 31 }

const userValidators: Validators<User> = {
  id: (v) => (v.length > 0 ? null : "required"),
  name: (v) => (v.trim() ? null : "required"),
  email: (v) => (v.includes("@") ? null : "invalid email"),
  age: (v) => (v >= 0 ? null : "must be >= 0"),
}

test("updateUser applies a partial patch without mutating", () => {
  const patch: UserPatch = { name: "Ana B." }
  const updated = updateUser(ana, patch)
  assert.deepEqual(updated, { ...ana, name: "Ana B." })
  assert.equal(ana.name, "Ana")
  assert.deepEqual(updateUser(ana, {}), ana)
})

test("toPreview keeps only id and name", () => {
  assert.deepEqual(toPreview(ana), { id: "u1", name: "Ana" })
})

test("validate returns only the failing fields", () => {
  assert.deepEqual(validate(ana, userValidators), {})
  const errors = validate({ ...ana, email: "nope", age: -1 }, userValidators)
  assert.deepEqual(errors, { email: "invalid email", age: "must be >= 0" })
  const emailError: string | undefined = errors.email
  assert.equal(emailError, "invalid email")
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error a patch can't change the id
  const idPatch: UserPatch = { id: "u2" }
  // @ts-expect-error age is still a number inside a patch
  const badAge: UserPatch = { age: "old" }
  const preview = toPreview(ana)
  // @ts-expect-error a preview has no email
  preview.email
  // @ts-expect-error a preview is read-only
  preview.name = "x"
  // @ts-expect-error every field of User needs a validator
  const missing: Validators<User> = { id: () => null, name: () => null, email: () => null }
  const wrongParam: Validators<User> = {
    ...userValidators,
    // @ts-expect-error age's validator receives a number, not a string
    age: (v: string) => null,
  }
  // @ts-expect-error errors only has User's keys
  validate(ana, userValidators).phone
  return [idPatch, badAge, missing, wrongParam]
}
