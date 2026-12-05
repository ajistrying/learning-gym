// Inventory service, part 2: the repository port and an in-memory adapter.
import { stockLevel } from "./domain.ts"
import type { DomainError, Quantity, Result, Sku, StockEvent } from "./domain.ts"

export type Product = { sku: Sku; name: string; reorderLevel: Quantity }

// TODO: declare the methods the application needs (see the lesson for the exact list).
export interface InventoryRepository {}

export class InMemoryInventoryRepository implements InventoryRepository {}

export async function currentStock(repo: InventoryRepository, sku: Sku): Promise<Result<Quantity, DomainError>> {
  throw new Error("not implemented")
}
