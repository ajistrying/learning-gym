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
  let users: InMemoryUsers
  let send: ReturnType<typeof mock.fn<Mailer["send"]>>
  let service: SignupService

  beforeEach(() => {
    users = new InMemoryUsers()
    send = mock.fn<Mailer["send"]>()
    service = new SignupService(users, { send })
  })

  test("stores the user under the normalized email and returns it", () => {
    const user = service.signup("  Ada@X.io ", "Ada")
    assert.deepEqual(user, { email: "ada@x.io", name: "Ada" })
    assert.deepEqual(users.findByEmail("ada@x.io"), user)
  })

  test("sends exactly one welcome mail to the normalized address", () => {
    service.signup("  Ada@X.io ", "Ada")
    assert.equal(send.mock.callCount(), 1)
    assert.deepEqual(send.mock.calls[0]?.arguments, [
      { to: "ada@x.io", subject: "Welcome, Ada!", body: "Thanks for signing up." },
    ])
  })

  test("rejects an email that is already taken, even with different case and spaces", () => {
    users.save({ email: "ada@x.io", name: "Ada" })
    assert.throws(() => service.signup(" ADA@x.io", "Imposter"), { message: "email taken" })
    assert.deepEqual(users.findByEmail("ada@x.io"), { email: "ada@x.io", name: "Ada" })
    assert.equal(send.mock.callCount(), 0)
  })

  test("sends no mail when saving fails", () => {
    mock.method(users, "save", () => {
      throw new Error("db down")
    })
    assert.throws(() => service.signup("ada@x.io", "Ada"), { message: "db down" })
    assert.equal(send.mock.callCount(), 0)
    mock.restoreAll()
  })
})
