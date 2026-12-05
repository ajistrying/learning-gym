export interface Clock {
  now(): number
}

export type MemoOptions<A extends unknown[]> = {
  ttlMs: number
  clock?: Clock
  key?: (...args: A) => string
}

export type Memoized<A extends unknown[], T> = ((...args: A) => Promise<T>) & { clear(): void }

const systemClock: Clock = { now: () => Date.now() }

export function memoizeAsync<A extends unknown[], T>(
  fn: (...args: A) => Promise<T>,
  { ttlMs, clock = systemClock, key = (...args) => JSON.stringify(args) }: MemoOptions<A>,
): Memoized<A, T> {
  // Cache the promise, not the value: a second caller during the first request gets the same promise.
  // shortcut: expired entries stay until their key is requested again; add a sweep or LRU if keys are unbounded.
  type Entry = { promise: Promise<T>; expiresAt: number }
  const cache = new Map<string, Entry>()

  const memoized = (...args: A): Promise<T> => {
    const k = key(...args)
    const hit = cache.get(k)
    if (hit && clock.now() < hit.expiresAt) return hit.promise

    const entry: Entry = { promise: fn(...args), expiresAt: Infinity } // in flight: never expires
    cache.set(k, entry)
    entry.promise.then(
      () => {
        entry.expiresAt = clock.now() + ttlMs // TTL counts from when the value arrived
      },
      () => {
        if (cache.get(k) === entry) cache.delete(k) // don't cache failures; a newer entry may have replaced us
      },
    )
    return entry.promise
  }
  return Object.assign(memoized, { clear: () => cache.clear() })
}
