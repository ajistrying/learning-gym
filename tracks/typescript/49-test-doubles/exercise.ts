// Write node:test tests for ./impl.ts (read impl.ts for the spec; don't edit it).
//
// Give SignupService a hand-written fake UserRepo (real behaviour, in memory) and a spy for the
// Mailer (records calls). Assert on state where state is the outcome, and on calls only where the
// call IS the behaviour (the welcome mail). `gym check` runs your tests against impl.ts (must pass)
// and against planted buggy variants (each must make at least one test fail).
import { beforeEach, describe, mock, test } from "node:test"
import assert from "node:assert/strict"
import { SignupService, type Mailer, type User, type UserRepo } from "./impl.ts"

/** A fake: a working, in-memory implementation of the interface. */
class InMemoryUsers implements UserRepo {
  byEmail = new Map<string, User>()
  findByEmail(email: string): User | undefined {
    return this.byEmail.get(email)
  }
  save(user: User): void {
    this.byEmail.set(user.email, user)
  }
}

describe("SignupService.signup", () => {
  test("stores the new user", () => {
    const users = new InMemoryUsers()
    const mailer: Mailer = { send: () => {} }
    new SignupService(users, mailer).signup("ada@x.io", "Ada")
    assert.deepEqual(users.findByEmail("ada@x.io"), { email: "ada@x.io", name: "Ada" })
  })

  // TODO: the welcome mail (a spy: mock.fn), normalization, duplicates, and what happens when saving fails.
})
