// The "bag of optionals": every field is maybe-there, so nonsense like
// { status: "success" } (no data) or { status: "idle", error: "x" } type-checks.
// Refactor FetchState into a discriminated union (see lesson.md).
export type FetchState = {
  status: "idle" | "loading" | "success" | "error"
  data?: string[]
  error?: string
}

export function assertNever(value: never): never {
  throw new Error("not implemented")
}

export function describe(state: FetchState): string {
  throw new Error("not implemented")
}
