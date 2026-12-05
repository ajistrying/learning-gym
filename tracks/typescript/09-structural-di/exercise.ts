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
  constructor(deps: Deps) {
    throw new Error("not implemented")
  }

  request(email: string): void {
    throw new Error("not implemented")
  }

  redeem(token: string): string | undefined {
    throw new Error("not implemented")
  }
}
