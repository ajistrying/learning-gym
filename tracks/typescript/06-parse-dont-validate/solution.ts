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
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

export function assertString(value: unknown, field: string): asserts value is string {
  if (typeof value !== "string") throw new ParseError(`${field}: expected string`)
}

export function parseUser(input: unknown): User {
  if (!isRecord(input)) throw new ParseError("user: expected object")
  const { id, name, tags, nickname } = input
  if (typeof id !== "number" || !Number.isInteger(id) || id <= 0) throw new ParseError("id: expected positive integer")
  assertString(name, "name")
  if (name.trim() === "") throw new ParseError("name: expected non-empty string")
  if (!Array.isArray(tags)) throw new ParseError("tags: expected array")
  const parsedTags = tags.map((tag, i) => {
    assertString(tag, `tags[${i}]`)
    return tag
  })
  const user: User = { id, name: name.trim(), tags: parsedTags }
  if (nickname !== undefined) {
    assertString(nickname, "nickname")
    user.nickname = nickname
  }
  return user
}

export function parseUsers(json: string): User[] {
  let data: unknown
  try {
    data = JSON.parse(json)
  } catch {
    throw new ParseError("json: invalid JSON")
  }
  if (!Array.isArray(data)) throw new ParseError("users: expected array")
  return data.map(parseUser)
}
