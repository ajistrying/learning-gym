export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }

export function ok<T>(value: T): Result<T, never> {
  return { ok: true, value }
}

export function err<E>(error: E): Result<never, E> {
  return { ok: false, error }
}

export function map<T, U, E>(result: Result<T, E>, f: (value: T) => U): Result<U, E> {
  return result.ok ? ok(f(result.value)) : result
}

export function andThen<T, U, E, F>(result: Result<T, E>, f: (value: T) => Result<U, F>): Result<U, E | F> {
  return result.ok ? f(result.value) : result
}

export type AgeError = "not-a-number" | "negative" | "too-old"
export type SignupError = "empty-name" | AgeError
export type Signup = { name: string; age: number; adult: boolean }

export function parseAge(input: string): Result<number, AgeError> {
  const trimmed = input.trim()
  if (!/^-?\d+$/.test(trimmed)) return err("not-a-number")
  const age = Number(trimmed)
  if (age < 0) return err("negative")
  if (age > 150) return err("too-old")
  return ok(age)
}

function parseName(input: string): Result<string, "empty-name"> {
  const name = input.trim()
  return name ? ok(name) : err("empty-name")
}

export function signup(form: { name: string; age: string }): Result<Signup, SignupError> {
  return andThen(parseName(form.name), (name) =>
    map(parseAge(form.age), (age) => ({ name, age, adult: age >= 18 })),
  )
}
