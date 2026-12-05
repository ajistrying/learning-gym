export type User = {
  id: number
  name: string
  tags: string[]
  nickname?: string
}

export class ParseError extends Error {
  override name = "ParseError"
}

export function isRecord(value: unknown): value is Record<string, unknown> {
  throw new Error("not implemented")
}

export function assertString(value: unknown, field: string): asserts value is string {
  throw new Error("not implemented")
}

export function parseUser(input: unknown): User {
  throw new Error("not implemented")
}

export function parseUsers(json: string): User[] {
  throw new Error("not implemented")
}
