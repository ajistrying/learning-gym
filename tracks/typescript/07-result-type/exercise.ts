export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }

export function ok<T>(value: T): Result<T, never> {
  throw new Error("not implemented")
}

export function err<E>(error: E): Result<never, E> {
  throw new Error("not implemented")
}

export function map<T, U, E>(result: Result<T, E>, f: (value: T) => U): Result<U, E> {
  throw new Error("not implemented")
}

export function andThen<T, U, E, F>(result: Result<T, E>, f: (value: T) => Result<U, F>): Result<U, E | F> {
  throw new Error("not implemented")
}

export type AgeError = "not-a-number" | "negative" | "too-old"
export type SignupError = "empty-name" | AgeError
export type Signup = { name: string; age: number; adult: boolean }

export function parseAge(input: string): Result<number, AgeError> {
  throw new Error("not implemented")
}

export function signup(form: { name: string; age: string }): Result<Signup, SignupError> {
  throw new Error("not implemented")
}
