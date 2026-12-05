import { describe, test } from "node:test"
import type { TestContext } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { _resetForTests, addWatch, checkPrices, createPriceWatcher, httpPriceSource } from "./exercise.ts"
import type { Clock, FetchLike, Notifier, PriceSource, PriceWatcherDeps } from "./exercise.ts"

const MIN = 60_000
const START = Date.parse("2026-01-01T00:00:00Z")

// ---- 1. Characterization tests: pin today's behaviour through the legacy entry points. ----------
// This is what testing legacy code looks like: patch fetch, console.log and Date globally, and reset
// module state by hand. They pass on the legacy code and must keep passing after the refactor.

function patchGlobals(t: TestContext, prices: Record<string, number | "error">) {
  const fetched: string[] = []
  const logs: string[] = []
  t.mock.method(globalThis, "fetch", async (url: string) => {
    fetched.push(url)
    const price = prices[decodeURIComponent(url.split("/").pop() ?? "")]
    return price === "error"
      ? new Response("down", { status: 503 })
      : new Response(JSON.stringify({ priceCents: price }), { status: 200 })
  })
  t.mock.method(console, "log", (line: string) => void logs.push(line))
  t.mock.timers.enable({ apis: ["Date"], now: START })
  _resetForTests()
  return { fetched, logs, advance: (ms: number) => t.mock.timers.tick(ms) }
}

describe("characterization (legacy entry points)", () => {
  test("alerts when the price is at or below the target", async (t) => {
    const g = patchGlobals(t, { "kb-1": 4999, "mouse 2": 2500 })
    addWatch({ productId: "kb-1", email: "ana@x.io", targetCents: 4999 })
    addWatch({ productId: "mouse 2", email: "ana@x.io", targetCents: 2000 })
    assert.equal(await checkPrices(), 1)
    assert.deepEqual(g.logs, ["[price-watch] ALERT ana@x.io: kb-1 is now $49.99 (target $49.99)"])
    assert.deepEqual(g.fetched, ["https://prices.example.com/products/kb-1", "https://prices.example.com/products/mouse%202"])
  })

  test("prices are cached per product for 5 minutes", async (t) => {
    const g = patchGlobals(t, { "kb-1": 9000 })
    addWatch({ productId: "kb-1", email: "a@x.io", targetCents: 100 })
    addWatch({ productId: "kb-1", email: "b@x.io", targetCents: 100 })
    await checkPrices()
    g.advance(5 * MIN - 1)
    await checkPrices()
    assert.equal(g.fetched.length, 1)
    g.advance(1)
    await checkPrices()
    assert.equal(g.fetched.length, 2)
  })

  test("the same person and product are alerted at most once a day", async (t) => {
    const g = patchGlobals(t, { "kb-1": 100 })
    addWatch({ productId: "kb-1", email: "a@x.io", targetCents: 500 })
    assert.equal(await checkPrices(), 1)
    g.advance(24 * 60 * MIN - 1)
    assert.equal(await checkPrices(), 0)
    g.advance(1)
    assert.equal(await checkPrices(), 1)
    assert.equal(g.logs.length, 2)
  })

  test("an API error rejects the whole check", async (t) => {
    patchGlobals(t, { "kb-1": "error" })
    addWatch({ productId: "kb-1", email: "a@x.io", targetCents: 500 })
    await assert.rejects(checkPrices(), { message: "price API returned 503 for kb-1" })
  })

  test("targets must be positive whole cents", (t) => {
    patchGlobals(t, {})
    assert.throws(() => addWatch({ productId: "p", email: "a@x.io", targetCents: 0 }), /positive integer/)
    assert.throws(() => addWatch({ productId: "p", email: "a@x.io", targetCents: 9.5 }), /positive integer/)
  })
})

// ---- 2. The same behaviour through the seams: plain fakes, no globals touched. ------------------

function fakes(priceList: Record<string, number>) {
  const fetched: string[] = []
  const sent: Array<[string, string]> = []
  const time = { t: START }
  const prices: PriceSource = {
    async priceCents(id) {
      fetched.push(id)
      const p = priceList[id]
      if (p === undefined) throw new Error(`unknown ${id}`)
      return p
    },
  }
  const clock: Clock = { now: () => time.t }
  const notifier: Notifier = { send: async (email, message) => void sent.push([email, message]) }
  const deps: PriceWatcherDeps = { prices, clock, notifier }
  return { deps, fetched, sent, time }
}

describe("createPriceWatcher (injected ports)", () => {
  test("alerts through the notifier", async () => {
    const f = fakes({ "kb-1": 4999, m: 2500 })
    const w = createPriceWatcher(f.deps)
    w.addWatch({ productId: "kb-1", email: "ana@x.io", targetCents: 5000 })
    w.addWatch({ productId: "m", email: "ana@x.io", targetCents: 2000 })
    assert.equal(await w.checkPrices(), 1)
    assert.deepEqual(f.sent, [["ana@x.io", "kb-1 is now $49.99 (target $50.00)"]])
  })

  test("caches prices for 5 minutes of injected time", async () => {
    const f = fakes({ p: 900 })
    const w = createPriceWatcher(f.deps)
    w.addWatch({ productId: "p", email: "a@x.io", targetCents: 100 })
    w.addWatch({ productId: "p", email: "b@x.io", targetCents: 100 })
    await w.checkPrices()
    f.time.t += 5 * MIN - 1
    await w.checkPrices()
    assert.deepEqual(f.fetched, ["p"])
    f.time.t += 1
    await w.checkPrices()
    assert.deepEqual(f.fetched, ["p", "p"])
  })

  test("24-hour cooldown per person and product", async () => {
    const f = fakes({ p: 100 })
    const w = createPriceWatcher(f.deps)
    w.addWatch({ productId: "p", email: "a@x.io", targetCents: 500 })
    w.addWatch({ productId: "p", email: "b@x.io", targetCents: 500 })
    assert.equal(await w.checkPrices(), 2)
    f.time.t += 24 * 60 * MIN - 1
    assert.equal(await w.checkPrices(), 0)
    f.time.t += 1
    assert.equal(await w.checkPrices(), 2)
  })

  test("validates targets", () => {
    const w = createPriceWatcher(fakes({}).deps)
    assert.throws(() => w.addWatch({ productId: "p", email: "a@x.io", targetCents: -1 }), /positive integer/)
  })

  test("watchers don't share state", async () => {
    const f = fakes({ p: 100 })
    const a = createPriceWatcher(f.deps)
    const b = createPriceWatcher(f.deps)
    a.addWatch({ productId: "p", email: "a@x.io", targetCents: 500 })
    assert.equal(await b.checkPrices(), 0)
    assert.equal(await a.checkPrices(), 1)
  })
})

describe("httpPriceSource (the HTTP adapter)", () => {
  const reply = (status: number, body: unknown): FetchLike => async () => ({ ok: status < 400, status, json: async () => body })

  test("builds the URL and reads priceCents", async () => {
    const urls: string[] = []
    const fetchFn: FetchLike = async (url) => (urls.push(url), { ok: true, status: 200, json: async () => ({ priceCents: 1999 }) })
    assert.equal(await httpPriceSource("https://api.test", fetchFn).priceCents("a b"), 1999)
    assert.deepEqual(urls, ["https://api.test/products/a%20b"])
  })

  test("non-2xx responses reject", async () => {
    await assert.rejects(httpPriceSource("https://api.test", reply(404, {})).priceCents("x"), /404 for x/)
  })

  test("a malformed payload is rejected at the boundary", async () => {
    for (const body of [{}, { priceCents: "12" }, { priceCents: 1.5 }, null, []]) {
      await assert.rejects(httpPriceSource("https://api.test", reply(200, body)).priceCents("x"), /bad price payload/)
    }
  })
})

// ---- 3. Structure: each global is touched in one adapter only; no module-level state. ----------

describe("structure", () => {
  const src = readFileSync(new URL("./exercise.ts", import.meta.url), "utf8")
  const count = (re: RegExp) => (src.match(re) ?? []).length

  test("Date.now() appears once (the system clock adapter)", () => {
    assert.ok(count(/Date\.now\(\)/g) <= 1, `found ${count(/Date\.now\(\)/g)}`)
  })

  test("console and fetch appear once each", () => {
    assert.ok(count(/\bconsole\.\w/g) <= 1)
    assert.ok(count(/\bfetch\(/g) <= 1)
  })

  test("no module-level Map or array state", () => {
    assert.doesNotMatch(src, /^(const|let) \w+(: [^=]+)? = (new Map|\[\])/m)
  })
})
