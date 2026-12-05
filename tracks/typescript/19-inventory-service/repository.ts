// Inventory service, part 2 (done): the repository port and an in-memory adapter.
import { stockLevel } from "./domain.ts"
import type { DomainError, Quantity, Result, Sku, StockEvent } from "./domain.ts"

export type Product = { sku: Sku; name: string; reorderLevel: Quantity }

/** What the application needs from storage, in domain terms. Async because real storage is. */
export interface InventoryRepository {
  /** Insert, or replace the product with the same SKU. */
  saveProduct(product: Product): Promise<void>
  findProduct(sku: Sku): Promise<Product | undefined>
  /** Sorted by SKU. */
  listProducts(): Promise<Product[]>
  append(event: StockEvent): Promise<void>
  /** That SKU's events, oldest first. */
  eventsFor(sku: Sku): Promise<StockEvent[]>
}

export class InMemoryInventoryRepository implements InventoryRepository {
  readonly #products = new Map<Sku, Product>()
  readonly #events: StockEvent[] = []

  // Copy on the way in and out, so callers can't mutate stored state behind our back
  // (a real database gives you that for free).
  async saveProduct(product: Product): Promise<void> {
    this.#products.set(product.sku, { ...product })
  }

  async findProduct(sku: Sku): Promise<Product | undefined> {
    const product = this.#products.get(sku)
    return product && { ...product }
  }

  async listProducts(): Promise<Product[]> {
    return [...this.#products.values()].sort((a, b) => a.sku.localeCompare(b.sku)).map((p) => ({ ...p }))
  }

  async append(event: StockEvent): Promise<void> {
    this.#events.push({ ...event })
  }

  async eventsFor(sku: Sku): Promise<StockEvent[]> {
    return this.#events.filter((e) => e.sku === sku).map((e) => ({ ...e }))
  }
}

/** Depends only on the interface: works with any repository. */
export async function currentStock(repo: InventoryRepository, sku: Sku): Promise<Result<Quantity, DomainError>> {
  return stockLevel(await repo.eventsFor(sku))
}
