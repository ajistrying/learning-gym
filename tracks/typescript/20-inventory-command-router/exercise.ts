// Inventory service, part 4: the edge. Untrusted input in, typed commands dispatched to the service.
import { err, ok, parseQuantity, parseSku } from "./domain.ts"
import type { DomainError, Quantity, Result, Sku } from "./domain.ts"
import type { InventoryRepository, Product } from "./repository.ts"
import type { InventoryService, Notifier, ServiceError } from "./service.ts"

export type Command =
  | { type: "register"; sku: Sku; name: string; reorderLevel: Quantity }
  | { type: "receive"; sku: Sku; qty: Quantity }
  | { type: "ship"; sku: Sku; qty: Quantity; orderId: string }
  | { type: "adjust"; sku: Sku; delta: number; reason: string }
  | { type: "stock"; sku: Sku }

export type CommandError = { kind: "invalid-command"; reason: string } | DomainError
export type Outcome = Result<Product | Quantity, ServiceError>
export type Dispatch = (command: Command) => Promise<Outcome>
export type Middleware = (next: Dispatch) => Dispatch

export function parseCommand(input: unknown): Result<Command, CommandError> {
  throw new Error("not implemented")
}

export function createDispatcher(service: InventoryService): Dispatch {
  throw new Error("not implemented")
}

export function compose(dispatch: Dispatch, ...middleware: Middleware[]): Dispatch {
  throw new Error("not implemented")
}

export function lowStockAlerts(repo: InventoryRepository, notifier: Notifier): Middleware {
  throw new Error("not implemented")
}

export async function handle(
  input: unknown,
  dispatch: Dispatch,
): Promise<Result<Product | Quantity, CommandError | ServiceError>> {
  throw new Error("not implemented")
}
