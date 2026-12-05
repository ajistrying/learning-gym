import { test } from "node:test"
import assert from "node:assert/strict"
import { InventoryService } from "./exercise.ts"
import type { Clock, Deps, IdGenerator, Notifier, ServiceError } from "./exercise.ts"
import { parseQuantity, parseSku } from "./domain.ts"
import type { Quantity, Result, Sku } from "./domain.ts"
import { InMemoryInventoryRepository } from "./repository.ts"
import type { Product } from "./repository.ts"

function unwrap<T, E>(result: Result<T, E>): T {
  if (!result.ok) throw new Error(`expected ok, got ${JSON.stringify(result.error)}`)
  return result.value
}
const sku = (s: string) => unwrap(parseSku(s))
const q = (n: number) => unwrap(parseQuantity(n))
const A = sku("AAA-0001")
const widget: Product = { sku: A, name: "Widget", reorderLevel: q(5) }

// Hand-written fakes: plain objects that satisfy the port interfaces.
function setup() {
  const repo = new InMemoryInventoryRepository()
  let t = Date.parse("2026-05-01T09:00:00Z")
  const clock: Clock = { now: () => new Date((t += 60_000)) }
  let n = 0
  const ids: IdGenerator = { next: () => `ev-${++n}` }
  const sent: string[] = []
  const notifier: Notifier = { notify: async (message) => void sent.push(message) }
  const service = new InventoryService({ repo, clock, ids, notifier })
  return { service, repo, sent }
}

test("registers a product once", async () => {
  const { service, repo } = setup()
  assert.deepEqual(await service.registerProduct(widget), { ok: true, value: widget })
  assert.deepEqual(await repo.findProduct(A), widget)
  assert.deepEqual(await service.registerProduct({ ...widget, name: "Other" }), {
    ok: false, error: { kind: "duplicate-product", sku: A },
  })
  assert.equal((await repo.findProduct(A))?.name, "Widget")
})

test("receive, ship, and adjust return the new level and record stamped events", async () => {
  const { service, repo } = setup()
  await service.registerProduct(widget)
  assert.deepEqual(await service.receive(A, q(10)), { ok: true, value: 10 })
  assert.deepEqual(await service.ship(A, q(4), "o-1"), { ok: true, value: 6 })
  assert.deepEqual(await service.adjust(A, -1, "damaged"), { ok: true, value: 5 })
  assert.deepEqual(await service.stock(A), { ok: true, value: 5 })
  assert.deepEqual(await repo.eventsFor(A), [
    { type: "received", id: "ev-1", sku: A, at: new Date("2026-05-01T09:01:00Z"), qty: 10 },
    { type: "shipped", id: "ev-2", sku: A, at: new Date("2026-05-01T09:02:00Z"), qty: 4, orderId: "o-1" },
    { type: "adjusted", id: "ev-3", sku: A, at: new Date("2026-05-01T09:03:00Z"), delta: -1, reason: "damaged" },
  ])
})

test("shipping notifies; other operations don't", async () => {
  const { service, sent } = setup()
  await service.registerProduct(widget)
  await service.receive(A, q(3))
  await service.ship(A, q(2), "o-7")
  await service.adjust(A, 1, "found")
  assert.deepEqual(sent, ["Shipped 2 x AAA-0001 for order o-7"])
})

test("insufficient stock is an error value; nothing is recorded or sent", async () => {
  const { service, repo, sent } = setup()
  await service.registerProduct(widget)
  await service.receive(A, q(2))
  assert.deepEqual(await service.ship(A, q(3), "o-1"), {
    ok: false, error: { kind: "insufficient-stock", sku: A, requested: 3, available: 2 },
  })
  assert.deepEqual(await service.adjust(A, -5, "lost"), {
    ok: false, error: { kind: "insufficient-stock", sku: A, requested: 5, available: 2 },
  })
  assert.equal((await repo.eventsFor(A)).length, 1)
  assert.deepEqual(sent, [])
})

test("operations on an unregistered SKU fail with unknown-product", async () => {
  const { service, repo } = setup()
  const B = sku("BBB-0002")
  const unknown = { ok: false, error: { kind: "unknown-product", sku: B } }
  assert.deepEqual(await service.stock(B), unknown)
  assert.deepEqual(await service.receive(B, q(1)), unknown)
  assert.deepEqual(await service.ship(B, q(1), "o-1"), unknown)
  assert.deepEqual(await service.adjust(B, 1, "x"), unknown)
  assert.deepEqual(await repo.eventsFor(B), [])
})

test("the service only uses its injected dependencies", async () => {
  const a = setup()
  const b = setup()
  await a.service.registerProduct(widget)
  assert.deepEqual(await b.service.stock(A), { ok: false, error: { kind: "unknown-product", sku: A } })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export async function typeTests(service: InventoryService, deps: Deps, s: Sku, qty: Quantity) {
  const r: Result<Quantity, ServiceError> = await service.ship(s, qty, "o-1")
  if (!r.ok && r.error.kind === "insufficient-stock") {
    const available: Quantity = r.error.available
  }
  // @ts-expect-error expected failures are values: you must check `ok` before reading `value`
  const level: Quantity = (await service.stock(s)).value
  // @ts-expect-error "out-of-cheese" is not a ServiceError
  if (!r.ok && r.error.kind === "out-of-cheese") {}
  // @ts-expect-error the service needs all of its ports
  new InventoryService({ repo: deps.repo, clock: deps.clock })
  // @ts-expect-error the clock port returns a Date
  new InventoryService({ ...deps, clock: { now: () => "2026-05-01" } })
  return [level]
}
