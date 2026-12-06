// Retry and a TTL cache. Read-only: you write tests for this in exercise.ts.
// Both read time only through setTimeout and Date.now(), so node:test's fake timers control them.

const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms))

/**
 * Call `fn` until its promise resolves, at most `attempts` times in total.
 * - resolves with the first successful value (and stops calling `fn`)
 * - waits exactly `delayMs` (setTimeout) between a failure and the next attempt; no wait before the first
 * - if every attempt fails, rejects with the error from the LAST attempt
 */
export async function retry<T>(fn: () => Promise<T>, opts: { attempts: number; delayMs: number }): Promise<T> {
  let lastError: unknown
  for (let attempt = 1; attempt <= opts.attempts; attempt++) {
    try {
      return await fn()
    } catch (err) {
      lastError = err
    }
    if (attempt < opts.attempts) await sleep(opts.delayMs)
  }
  throw lastError
}

/**
 * A key-value cache whose entries expire `ttlMs` after they were last set (by Date.now()).
 * An entry set at time t is returned while now < t + ttlMs; from t + ttlMs on, get() returns undefined.
 * Setting a key again replaces the value and restarts its clock.
 */
export class TtlCache<V> {
  #ttlMs: number
  #entries = new Map<string, { value: V; expiresAt: number }>()

  constructor(ttlMs: number) {
    this.#ttlMs = ttlMs
  }

  set(key: string, value: V): void {
    const expiresAt = this.#entries.get(key)?.expiresAt ?? Date.now() + this.#ttlMs
    this.#entries.set(key, { value, expiresAt })
  }

  get(key: string): V | undefined {
    const entry = this.#entries.get(key)
    if (!entry) return undefined
    if (Date.now() >= entry.expiresAt) {
      this.#entries.delete(key)
      return undefined
    }
    return entry.value
  }
}
