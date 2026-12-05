// Inventory service, part 3 (done): the application service. Orchestrates domain + ports; owns no I/O.
import { err, ok, stockLevel, applyEvent } from "./domain.ts"
import type { DomainError, Quantity, Result, Sku, StockEvent } from "./domain.ts"
import type { InventoryRepository, Product } from "./repository.ts"

export interface Clock {
  now(): Date
}
export interface IdGenerator {
  next(): string
}
export interface Notifier {
  notify(message: string): Promise<void>
}
export type Deps = { repo: InventoryRepository; clock: Clock; ids: IdGenerator; notifier: Notifier }

export type ServiceError =
  | DomainError
  | { kind: "unknown-product"; sku: Sku }
  | { kind: "duplicate-product"; sku: Sku }

// Omit applied to each union member separately (plain Omit would merge the variants).
type DistributiveOmit<T, K extends PropertyKey> = T extends unknown ? Omit<T, K> : never
type EventDetails = DistributiveOmit<StockEvent, "id" | "sku" | "at">

export class InventoryService {
  readonly #deps: Deps

  constructor(deps: Deps) {
    this.#deps = deps
  }

  async registerProduct(product: Product): Promise<Result<Product, ServiceError>> {
    if (await this.#deps.repo.findProduct(product.sku)) return err({ kind: "duplicate-product", sku: product.sku })
    await this.#deps.repo.saveProduct(product)
    return ok(product)
  }

  async stock(sku: Sku): Promise<Result<Quantity, ServiceError>> {
    if (!(await this.#deps.repo.findProduct(sku))) return err({ kind: "unknown-product", sku })
    return stockLevel(await this.#deps.repo.eventsFor(sku))
  }

  receive(sku: Sku, qty: Quantity): Promise<Result<Quantity, ServiceError>> {
    return this.#record(sku, { type: "received", qty })
  }

  async ship(sku: Sku, qty: Quantity, orderId: string): Promise<Result<Quantity, ServiceError>> {
    const result = await this.#record(sku, { type: "shipped", qty, orderId })
    if (result.ok) await this.#deps.notifier.notify(`Shipped ${qty} x ${sku} for order ${orderId}`)
    return result
  }

  adjust(sku: Sku, delta: number, reason: string): Promise<Result<Quantity, ServiceError>> {
    return this.#record(sku, { type: "adjusted", delta, reason })
  }

  // shortcut: read-then-append isn't atomic; a real database needs a transaction or a version check.
  async #record(sku: Sku, details: EventDetails): Promise<Result<Quantity, ServiceError>> {
    const level = await this.stock(sku)
    if (!level.ok) return level
    const event: StockEvent = { ...details, id: this.#deps.ids.next(), sku, at: this.#deps.clock.now() }
    const next = applyEvent(level.value, event)
    if (next.ok) await this.#deps.repo.append(event)
    return next
  }
}
