export type FetchState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "success"; data: string[] }
  | { status: "error"; error: string }

export function assertNever(value: never): never {
  throw new Error(`Unexpected value: ${JSON.stringify(value)}`)
}

export function describe(state: FetchState): string {
  switch (state.status) {
    case "idle":
      return "idle"
    case "loading":
      return "loading"
    case "success":
      return `loaded ${state.data.length} items`
    case "error":
      return `failed: ${state.error}`
    default:
      return assertNever(state)
  }
}
