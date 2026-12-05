import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { InMemoryInventoryRepository, currentStock } from "./exercise.ts"
import type { InventoryRepository, Product } from "./exercise.ts"
import { parseQuantity, parseSku } from "./domain.ts"
import type { Quantity, Result, Sku, StockEvent } from "./domain.ts"

function unwrap<T, E>(result: Result<T, E>): T {
  if (!result.ok) throw new Error(`expected ok, got ${JSON.stringify(result.error)}`)
  return result.value
}
const sku = (s: string) => unwrap(parseSku(s))
const q = (n: number) => unwrap(parseQuantity(n))
const at = new Date("2026-05-01T09:00:00Z")
const A = sku("AAA-0001")
const B = sku("BBB-0002")
const widget: Product = { sku: A, name: "Widget", reorderLevel: q(5) }

// A contract: any InventoryRepository implementation must pass these. Today there's one; a
// Postgres adapter would run the same suite.
function repositoryContract(name: string, make: () => InventoryRepository) {
  describe(`${name} satisfies the InventoryRepository contract`, () => {
    test("saves, finds, and replaces products by SKU", async () => {
      const repo = make()
      assert.equal(await repo.findProduct(A), undefined)
      await repo.saveProduct(widget)
      assert.deepEqual(await repo.findProduct(A), widget)
      await repo.saveProduct({ ...widget, name: "Widget v2" })
      assert.deepEqual(await repo.findProduct(A), { ...widget, name: "Widget v2" })
    })

    test("lists products sorted by SKU", async () => {
      const repo = make()
      const gadget: Product = { sku: B, name: "Gadget", reorderLevel: q(1) }
      await repo.saveProduct(gadget)
      await repo.saveProduct(widget)
      assert.deepEqual(await repo.listProducts(), [widget, gadget])
    })

    test("stored state can't be changed through returned or saved objects", async () => {
      const repo = make()
      const mine = { ...widget }
      await repo.saveProduct(mine)
      mine.name = "changed after save"
      const found = await repo.findProduct(A)
      assert.ok(found)
      found.name = "changed after find"
      ;(await repo.listProducts()).pop()
      assert.deepEqual(await repo.listProducts(), [widget])
    })

    test("appends events and returns one SKU's events, oldest first", async () => {
      const repo = make()
      const e1: StockEvent = { type: "received", id: "e1", sku: A, at, qty: q(10) }
      const e2: StockEvent = { type: "received", id: "e2", sku: B, at, qty: q(3) }
      const e3: StockEvent = { type: "shipped", id: "e3", sku: A, at, qty: q(4), orderId: "o1" }
      for (const e of [e1, e2, e3]) await repo.append(e)
      assert.deepEqual(await repo.eventsFor(A), [e1, e3])
      assert.deepEqual(await repo.eventsFor(B), [e2])
      assert.deepEqual(await repo.eventsFor(sku("CCC-0003")), [])
      ;(await repo.eventsFor(A)).length = 0
      assert.equal((await repo.eventsFor(A)).length, 2)
    })
  })
}

repositoryContract("InMemoryInventoryRepository", () => new InMemoryInventoryRepository())

test("each in-memory repository has its own state", async () => {
  const one = new InMemoryInventoryRepository()
  await one.saveProduct(widget)
  assert.deepEqual(await new InMemoryInventoryRepository().listProducts(), [])
})

test("currentStock works with any InventoryRepository, even a hand-rolled fake", async () => {
  const events: StockEvent[] = [
    { type: "received", id: "e1", sku: A, at, qty: q(10) },
    { type: "adjusted", id: "e2", sku: A, at, delta: -3, reason: "damaged" },
  ]
  // No class, no `implements`: an object literal with the right shape is an InventoryRepository.
  const fake: InventoryRepository = {
    saveProduct: async () => {},
    findProduct: async () => undefined,
    listProducts: async () => [],
    append: async () => {},
    eventsFor: async (s) => events.filter((e) => e.sku === s),
  }
  assert.deepEqual(await currentStock(fake, A), { ok: true, value: 7 })
  assert.deepEqual(await currentStock(fake, B), { ok: true, value: 0 })
})

test("currentStock through the in-memory repository", async () => {
  const repo = new InMemoryInventoryRepository()
  await repo.append({ type: "received", id: "e1", sku: A, at, qty: q(2) })
  await repo.append({ type: "shipped", id: "e2", sku: A, at, qty: q(2), orderId: "o1" })
  assert.deepEqual(await currentStock(repo, A), { ok: true, value: 0 })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export async function typeTests(repo: InventoryRepository, s: Sku, qty: Quantity) {
  const found: Product | undefined = await repo.findProduct(s)
  // @ts-expect-error findProduct may return undefined
  const sure: Product = await repo.findProduct(s)
  // @ts-expect-error repositories take branded SKUs, not raw strings
  repo.eventsFor("AAA-0001")
  // @ts-expect-error only valid StockEvents can be appended
  repo.append({ type: "shipped", id: "e", sku: s, at: new Date(), qty })
  // @ts-expect-error repository methods are async: results must be awaited
  const list: Product[] = repo.listProducts()
  return [found, sure, list]
}
