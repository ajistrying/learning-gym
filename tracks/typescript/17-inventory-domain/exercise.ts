// Inventory service, part 1: the domain core. Pure types and functions, no I/O.
//
// This first draft uses plain primitives and a bag-of-optionals event. Any string is a "SKU",
// -3.5 is a "quantity", and a shipment without an orderId type-checks. Tighten it.

export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }
export const ok = <T>(value: T): Result<T, never> => ({ ok: true, value })
export const err = <E>(error: E): Result<never, E> => ({ ok: false, error })

export type Sku = string
export type Quantity = number

export type DomainError =
  | { kind: "invalid-sku"; input: string }
  | { kind: "invalid-quantity"; input: number }
  | { kind: "insufficient-stock"; sku: Sku; requested: number; available: Quantity }

export function parseSku(input: string): Result<Sku, DomainError> {
  throw new Error("not implemented")
}

export function parseQuantity(input: number): Result<Quantity, DomainError> {
  throw new Error("not implemented")
}

export type StockEvent = {
  type: "received" | "shipped" | "adjusted"
  id: string
  sku: Sku
  at: Date
  qty?: Quantity
  orderId?: string
  delta?: number
  reason?: string
}

export function applyEvent(onHand: Quantity, event: StockEvent): Result<Quantity, DomainError> {
  throw new Error("not implemented")
}

export function stockLevel(events: readonly StockEvent[]): Result<Quantity, DomainError> {
  throw new Error("not implemented")
}
