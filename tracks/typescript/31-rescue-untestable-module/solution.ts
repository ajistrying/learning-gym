// Price watcher. The logic lives in createPriceWatcher and only talks to its ports; the adapters at
// the bottom are the only code that touches fetch, Date and console:

const API_BASE = "https://prices.example.com"
const CACHE_TTL_MS = 5 * 60 * 1000
const ALERT_COOLDOWN_MS = 24 * 60 * 60 * 1000

export type Watch = { productId: string; email: string; targetCents: number }

export interface PriceSource {
  priceCents(productId: string): Promise<number>
}
export interface Clock {
  now(): number
}
export interface Notifier {
  send(email: string, message: string): Promise<void>
}
export type PriceWatcherDeps = { prices: PriceSource; clock: Clock; notifier: Notifier }
export type PriceWatcher = { addWatch(watch: Watch): void; checkPrices(): Promise<number> }

const dollars = (cents: number) => `$${(cents / 100).toFixed(2)}`

export function createPriceWatcher({ prices, clock, notifier }: PriceWatcherDeps): PriceWatcher {
  // State belongs to this watcher, not the module: two watchers never share a cache.
  const watches: Watch[] = []
  const priceCache = new Map<string, { cents: number; fetchedAt: number }>()
  const lastAlertAt = new Map<string, number>()

  async function currentPrice(productId: string): Promise<number> {
    const cached = priceCache.get(productId)
    if (cached && clock.now() - cached.fetchedAt < CACHE_TTL_MS) return cached.cents
    const cents = await prices.priceCents(productId)
    priceCache.set(productId, { cents, fetchedAt: clock.now() })
    return cents
  }

  function inCooldown(key: string): boolean {
    const last = lastAlertAt.get(key)
    return last !== undefined && clock.now() - last < ALERT_COOLDOWN_MS
  }

  return {
    addWatch(watch) {
      if (!Number.isInteger(watch.targetCents) || watch.targetCents <= 0) {
        throw new Error("targetCents must be a positive integer")
      }
      watches.push({ ...watch })
    },

    async checkPrices() {
      let alerts = 0
      for (const w of watches) {
        const cents = await currentPrice(w.productId)
        const key = `${w.email}|${w.productId}`
        if (cents > w.targetCents || inCooldown(key)) continue
        await notifier.send(w.email, `${w.productId} is now ${dollars(cents)} (target ${dollars(w.targetCents)})`)
        lastAlertAt.set(key, clock.now())
        alerts++
      }
      return alerts
    },
  }
}

// ---- adapters: the only code that touches the outside world -----------------------------------

export type FetchLike = (url: string) => Promise<{ ok: boolean; status: number; json(): Promise<unknown> }>

// The default looks `fetch` up at call time, so a test that patches globalThis.fetch still works.
export function httpPriceSource(baseUrl: string, fetchFn: FetchLike = (url) => fetch(url)): PriceSource {
  return {
    async priceCents(productId) {
      const res = await fetchFn(`${baseUrl}/products/${encodeURIComponent(productId)}`)
      if (!res.ok) throw new Error(`price API returned ${res.status} for ${productId}`)
      const body = await res.json()
      // Parse at the boundary: the rest of the code can trust the number.
      const cents = typeof body === "object" && body !== null && "priceCents" in body ? body.priceCents : undefined
      if (typeof cents !== "number" || !Number.isInteger(cents)) throw new Error(`bad price payload for ${productId}`)
      return cents
    },
  }
}

const systemClock: Clock = { now: () => Date.now() }

const consoleNotifier: Notifier = {
  async send(email, message) {
    console.log(`[price-watch] ALERT ${email}: ${message}`)
  },
}

// ---- legacy entry points, kept for existing callers: now just a composition root ---------------

const createDefault = () => createPriceWatcher({ prices: httpPriceSource(API_BASE), clock: systemClock, notifier: consoleNotifier })
let defaultWatcher = createDefault()

export const addWatch = (watch: Watch): void => defaultWatcher.addWatch(watch)
export const checkPrices = (): Promise<number> => defaultWatcher.checkPrices()
export function _resetForTests(): void {
  defaultWatcher = createDefault()
}
