// Inventory service, part 3: the application service.
//
// A first draft that works, but: it builds its own repository, reads the real clock, makes random
// ids, prints to the console, and reports expected failures by throwing. None of it can be tested
// deterministically, and callers can't see from the types what can go wrong.
// Refactor it to take its dependencies (ports) and return Results. See the lesson for the API.
import { randomUUID } from "node:crypto"
import { applyEvent, stockLevel } from "./domain.ts"
import type { DomainError, Quantity, Sku, StockEvent } from "./domain.ts"
import { InMemoryInventoryRepository } from "./repository.ts"
import type { Product } from "./repository.ts"

export class InventoryService {
  readonly #repo = new InMemoryInventoryRepository()

  async registerProduct(product: Product): Promise<Product> {
    if (await this.#repo.findProduct(product.sku)) throw new Error(`duplicate product ${product.sku}`)
    await this.#repo.saveProduct(product)
    return product
  }

  async stock(sku: Sku): Promise<Quantity> {
    if (!(await this.#repo.findProduct(sku))) throw new Error(`unknown product ${sku}`)
    const level = stockLevel(await this.#repo.eventsFor(sku))
    if (!level.ok) throw new Error(level.error.kind)
    return level.value
  }

  async receive(sku: Sku, qty: Quantity): Promise<Quantity> {
    const event: StockEvent = { type: "received", id: randomUUID(), sku, at: new Date(), qty }
    return this.#save(event)
  }

  async ship(sku: Sku, qty: Quantity, orderId: string): Promise<Quantity> {
    const event: StockEvent = { type: "shipped", id: randomUUID(), sku, at: new Date(), qty, orderId }
    const level = await this.#save(event)
    console.log(`Shipped ${qty} x ${sku} for order ${orderId}`)
    return level
  }

  async adjust(sku: Sku, delta: number, reason: string): Promise<Quantity> {
    const event: StockEvent = { type: "adjusted", id: randomUUID(), sku, at: new Date(), delta, reason }
    return this.#save(event)
  }

  async #save(event: StockEvent): Promise<Quantity> {
    const next = applyEvent(await this.stock(event.sku), event)
    if (!next.ok) throw new Error(errorMessage(next.error))
    await this.#repo.append(event)
    return next.value
  }
}

function errorMessage(error: DomainError): string {
  return error.kind === "insufficient-stock" ? `only ${error.available} of ${error.sku} left` : error.kind
}
