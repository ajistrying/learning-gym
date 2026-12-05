import { test } from "node:test"
import assert from "node:assert/strict"
import { setTimeout as sleep } from "node:timers/promises"
import { StockCache, type AuditSink, type WarehouseApi } from "./exercise.ts"

// A fake warehouse with real (tiny) network latency.
function fakeApi(stock: Record<string, number>): WarehouseApi {
  return {
    async fetchStock(sku) {
      await sleep(5)
      const qty = stock[sku]
      if (qty === undefined) throw new Error(`unknown sku ${sku}`)
      return qty
    },
  }
}

function fakeAudit(): AuditSink & { written: string[] } {
  const written: string[] = []
  return {
    written,
    async write(lines) {
      await sleep(5)
      written.push(...lines)
    },
  }
}

test("reserve rejects more units than are cached (already works)", () => {
  const cache = new StockCache(fakeApi({}), fakeAudit())
  assert.throws(() => cache.reserve("mug", 1), /not enough mug/)
})

test("allAvailable with no SKUs is true (already works)", async () => {
  const cache = new StockCache(fakeApi({}), fakeAudit())
  assert.equal(await cache.allAvailable([]), true)
})

test("refresh resolves after every SKU is cached", async () => {
  const cache = new StockCache(fakeApi({ mug: 3, cap: 0, tee: 12 }), fakeAudit())
  const count = await cache.refresh(["mug", "cap", "tee"])
  assert.equal(count, 3)
  assert.equal(cache.quantity("mug"), 3)
  assert.equal(cache.quantity("tee"), 12)
  cache.reserve("mug", 2)
  assert.equal(cache.quantity("mug"), 1)
})

test("allAvailable is false when any SKU is short", async () => {
  const cache = new StockCache(fakeApi({ mug: 3, cap: 0 }), fakeAudit())
  assert.equal(await cache.allAvailable(["mug", "cap"]), false)
  assert.equal(await cache.allAvailable(["mug"], 5), false)
  assert.equal(await cache.allAvailable(["mug"], 3), true)
})

test("close resolves only after the audit log is written", async () => {
  const audit = fakeAudit()
  const cache = new StockCache(fakeApi({ mug: 3 }), audit)
  await cache.refresh(["mug"])
  cache.reserve("mug", 1)
  await cache.close()
  assert.deepEqual(audit.written, ["refreshed mug=3", "reserved mugx1"])
})
