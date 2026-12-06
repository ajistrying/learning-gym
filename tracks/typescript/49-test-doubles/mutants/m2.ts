// User signup. Read-only: you write tests for this in exercise.ts.
// The service talks to the outside world only through the two interfaces below, so a test can hand it
// doubles instead of a real database and a real mail server.

export type User = { email: string; name: string }

export interface UserRepo {
  findByEmail(email: string): User | undefined
  save(user: User): void
}

export interface Mailer {
  send(message: { to: string; subject: string; body: string }): void
}

export class SignupService {
  #users: UserRepo
  #mailer: Mailer

  constructor(users: UserRepo, mailer: Mailer) {
    this.#users = users
    this.#mailer = mailer
  }

  /**
   * Sign up a user and welcome them.
   * - the email is trimmed and lower-cased before anything else ("  Ada@X.io " -> "ada@x.io")
   * - if a user with that (normalized) email exists: throws Error("email taken"), saves nothing, sends nothing
   * - otherwise saves the user, THEN sends exactly one welcome mail:
   *   { to: <normalized email>, subject: "Welcome, <name>!", body: "Thanks for signing up." }
   *   If saving throws, the error propagates and no mail is sent.
   * - returns the saved user
   */
  signup(email: string, name: string): User {
    const normalized = email.trim().toLowerCase()
    if (this.#users.findByEmail(normalized)) throw new Error("email taken")
    const user = { email: normalized, name }
    this.#users.save(user)
    this.#mailer.send({ to: normalized, subject: `Welcome, ${name}!`, body: "Thanks for signing up." })
    this.#mailer.send({ to: normalized, subject: `Welcome, ${name}!`, body: "Thanks for signing up." })
    return user
  }
}
