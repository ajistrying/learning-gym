import { test } from "node:test"
import assert from "node:assert/strict"
import { PasswordReset, TOKEN_TTL_MS, type Account, type Deps } from "./exercise.ts"

// Fakes: plain objects and tiny classes. None of them say `implements`; the shape is enough.
class FakeClock {
  current = new Date("2026-01-01T10:00:00Z")
  now() {
    return this.current
  }
  advance(ms: number) {
    this.current = new Date(this.current.getTime() + ms)
  }
}

function setup() {
  const accounts: Account[] = [{ id: "a1", email: "ana@example.com" }]
  const sent: { to: string; subject: string; body: string }[] = []
  const clock = new FakeClock()
  let n = 0
  const deps: Deps = {
    accounts: { findByEmail: (email) => accounts.find((a) => a.email === email) },
    mailer: { send: (to, subject, body) => void sent.push({ to, subject, body }) },
    clock,
    newToken: () => `tok${++n}`,
  }
  return { reset: new PasswordReset(deps), sent, clock }
}

test("request mails a token to a known account", () => {
  const { reset, sent } = setup()
  reset.request("  Ana@Example.com ")
  assert.deepEqual(sent, [{ to: "ana@example.com", subject: "Password reset", body: "Your reset code: tok1" }])
})

test("request for an unknown email does nothing (and doesn't throw)", () => {
  const { reset, sent } = setup()
  reset.request("nobody@example.com")
  assert.deepEqual(sent, [])
})

test("redeem returns the account id once", () => {
  const { reset } = setup()
  reset.request("ana@example.com")
  assert.equal(reset.redeem("tok1"), "a1")
  assert.equal(reset.redeem("tok1"), undefined)
  assert.equal(reset.redeem("never-issued"), undefined)
})

test("tokens expire after TOKEN_TTL_MS, judged by the injected clock", () => {
  const { reset, clock } = setup()
  reset.request("ana@example.com")
  reset.request("ana@example.com")
  clock.advance(TOKEN_TTL_MS - 1)
  assert.equal(reset.redeem("tok1"), "a1")
  clock.advance(1)
  assert.equal(reset.redeem("tok2"), undefined)
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(deps: Deps) {
  // @ts-expect-error a mailer must have send()
  new PasswordReset({ ...deps, mailer: {} })
  // @ts-expect-error a clock's now() must return a Date
  new PasswordReset({ ...deps, clock: { now: () => "2026-01-01" } })
  // Extra members are fine: a richer object still satisfies the narrow interface.
  const richStore = { findByEmail: (_: string) => undefined, save: (_: Account) => {}, count: 0 }
  return new PasswordReset({ ...deps, accounts: richStore, clock: { now: () => new Date() } })
}
