// Price watcher (legacy). Users watch a product and get an alert when its price drops to their
// target. It works in production. It also can't be tested without patching globals: it builds its
// own HTTP client, reads the real clock, keeps its state in module-level singletons, and "sends"
// alerts with console.log. See the lesson for the target design.

const API_BASE = "https://prices.example.com"
const CACHE_TTL_MS = 5 * 60 * 1000
const ALERT_COOLDOWN_MS = 24 * 60 * 60 * 1000

export type Watch = { productId: string; email: string; targetCents: number }

class PriceApi {
  #base: string
  constructor(base: string) {
    this.#base = base
  }

  async getPriceCents(productId: string): Promise<number> {
    const res = await fetch(`${this.#base}/products/${encodeURIComponent(productId)}`)
    if (!res.ok) throw new Error(`price API returned ${res.status} for ${productId}`)
    const body: any = await res.json()
    return body.priceCents
  }
}

// Shared by every caller (and every test) in the process.
const watches: Watch[] = []
const priceCache = new Map<string, { cents: number; fetchedAt: number }>()
const lastAlertAt = new Map<string, number>() // key: "email|productId"

export function addWatch(watch: Watch): void {
  if (!Number.isInteger(watch.targetCents) || watch.targetCents <= 0) {
    throw new Error("targetCents must be a positive integer")
  }
  watches.push({ ...watch })
}

/** Checks every watch once; returns how many alerts were sent. */
export async function checkPrices(): Promise<number> {
  const api = new PriceApi(API_BASE)
  let alerts = 0
  for (const w of watches) {
    let cached = priceCache.get(w.productId)
    if (!cached || Date.now() - cached.fetchedAt >= CACHE_TTL_MS) {
      cached = { cents: await api.getPriceCents(w.productId), fetchedAt: Date.now() }
      priceCache.set(w.productId, cached)
    }
    if (cached.cents > w.targetCents) continue

    const key = `${w.email}|${w.productId}`
    const last = lastAlertAt.get(key)
    if (last !== undefined && Date.now() - last < ALERT_COOLDOWN_MS) continue

    console.log(
      `[price-watch] ALERT ${w.email}: ${w.productId} is now $${(cached.cents / 100).toFixed(2)}` +
        ` (target $${(w.targetCents / 100).toFixed(2)})`,
    )
    lastAlertAt.set(key, Date.now())
    alerts++
  }
  return alerts
}

/** Tests have to call this between runs because the state is global. */
export function _resetForTests(): void {
  watches.length = 0
  priceCache.clear()
  lastAlertAt.clear()
}

// ---------------------------------------------------------------------------------------------
// TODO: the target design. Move the logic behind these seams; keep the three functions above
// working as thin wiring (the characterization tests call them).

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

export type FetchLike = (url: string) => Promise<{ ok: boolean; status: number; json(): Promise<unknown> }>

export function createPriceWatcher(deps: PriceWatcherDeps): PriceWatcher {
  throw new Error("not implemented")
}

export function httpPriceSource(baseUrl: string, fetchFn: FetchLike = (url) => fetch(url)): PriceSource {
  throw new Error("not implemented")
}
