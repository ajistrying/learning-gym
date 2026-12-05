export function groupBy<T, K extends PropertyKey>(items: Iterable<T>, keyFn: (item: T) => K): Partial<Record<K, T[]>> {
  const out: Partial<Record<K, T[]>> = {}
  for (const item of items) {
    const key = keyFn(item)
    const group = out[key]
    if (group) group.push(item)
    else out[key] = [item]
  }
  return out
}

export function pick<T extends object, K extends keyof T>(obj: T, keys: readonly K[]): Pick<T, K> {
  // Starts empty and is filled key by key; the loop is what makes the assertion true.
  const out = {} as Pick<T, K>
  for (const key of keys) out[key] = obj[key]
  return out
}

export function mapValues<T extends object, R>(obj: T, fn: (value: T[keyof T], key: keyof T) => R): { [K in keyof T]: R } {
  const out = {} as { [K in keyof T]: R }
  // Object.keys returns string[] because objects may have extra keys at runtime; for our own
  // input we accept that and narrow once, here.
  for (const key of Object.keys(obj) as (keyof T)[]) out[key] = fn(obj[key], key)
  return out
}

export type User = { id: number; name: string; email: string | null; tags: string[] }

export function parseUser(json: string): User {
  const data: unknown = JSON.parse(json)
  if (typeof data !== "object" || data === null) throw new TypeError("user must be an object")
  const { id, name, email = null, tags = [] } = data as Record<string, unknown>
  if (typeof id !== "number") throw new TypeError("user.id must be a number")
  if (typeof name !== "string") throw new TypeError("user.name must be a string")
  if (email !== null && typeof email !== "string") throw new TypeError("user.email must be a string or null")
  if (!Array.isArray(tags) || !tags.every((t) => typeof t === "string")) throw new TypeError("user.tags must be strings")
  return { id, name, email, tags }
}
