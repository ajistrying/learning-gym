// Small generic utilities. Read-only: you write TYPE-level tests for these in exercise.ts.
// Their runtime behaviour is simple; the value is in how precisely their types describe it.

/** Copy only `keys` from `obj`. Only keys that exist on `obj` are allowed; the result has exactly those keys. */
export function pick<T extends object, K extends keyof T>(obj: T, ...keys: K[]): Pick<T, K> {
  const out = {} as Pick<T, K>
  for (const k of keys) out[k] = obj[k]
  return out
}

/**
 * Group items by a key. The result's keys are exactly the possible keys (e.g. "admin" | "user"),
 * and each may be missing (no item had that key), so reading one gives `T[] | undefined`.
 */
export function groupBy<T, K extends PropertyKey>(items: readonly T[], keyOf: (item: T) => K): Partial<Record<K, T[]>> {
  const out: Partial<Record<K, T[]>> = {}
  for (const item of items) (out[keyOf(item)] ??= []).push(item)
  return out
}

/**
 * A typed event emitter. `Events` maps each event name to its payload type, e.g.
 * `new Emitter<{ login: { userId: string }; logout: undefined }>()`.
 * Only declared event names are accepted, and each handler/payload must match that event's type.
 */
export class Emitter<Events extends Record<string, unknown>> {
  #handlers: { [K in keyof Events]?: Array<(payload: Events[K]) => void> } = {}

  /** Subscribe; returns a function that unsubscribes. */
  on<K extends string>(name: K, handler: (payload: K extends keyof Events ? Events[K] : unknown) => void): () => void {
    const handlers = this.#handlers as Record<string, Array<(payload: unknown) => void>>
    const list = (handlers[name] ??= [])
    const h = handler as (payload: unknown) => void
    list.push(h)
    return () => void list.splice(list.indexOf(h), 1)
  }

  emit<K extends keyof Events>(name: K, payload: Events[K]): void {
    for (const handler of this.#handlers[name] ?? []) handler(payload)
  }
}
