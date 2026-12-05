// Narrow interfaces, owned by the code that uses them. Anything with the right shape fits.
export interface Clock {
  now(): Date
}

export interface Mailer {
  send(to: string, subject: string, body: string): void
}

export type Account = { id: string; email: string }

export interface AccountLookup {
  findByEmail(email: string): Account | undefined
}

export type Deps = {
  accounts: AccountLookup
  mailer: Mailer
  clock: Clock
  newToken: () => string
}

export const TOKEN_TTL_MS = 15 * 60 * 1000

export class PasswordReset {
  #deps: Deps
  #pending = new Map<string, { accountId: string; expiresAt: number }>()

  constructor(deps: Deps) {
    this.#deps = deps
  }

  request(email: string): void {
    const { accounts, mailer, clock, newToken } = this.#deps
    const account = accounts.findByEmail(email.trim().toLowerCase())
    if (!account) return // don't reveal which emails exist
    const token = newToken()
    this.#pending.set(token, { accountId: account.id, expiresAt: clock.now().getTime() + TOKEN_TTL_MS })
    mailer.send(account.email, "Password reset", `Your reset code: ${token}`)
  }

  redeem(token: string): string | undefined {
    const pending = this.#pending.get(token)
    this.#pending.delete(token) // single use, even if expired
    if (!pending || this.#deps.clock.now().getTime() >= pending.expiresAt) return undefined
    return pending.accountId
  }
}
