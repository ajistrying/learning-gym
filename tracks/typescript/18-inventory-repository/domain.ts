// Inventory service, part 1 (done): the domain core. Pure types and functions, no I/O.

export type Brand<T, B extends string> = T & { readonly __brand: B }
export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }
export const ok = <T>(value: T): Result<T, never> => ({ ok: true, value })
export const err = <E>(error: E): Result<never, E> => ({ ok: false, error })

/** "ABC-1234": three letters, a dash, four digits. Only `parseSku` makes one. */
export type Sku = Brand<string, "Sku">
/** A whole number of units, >= 0. Only `parseQuantity` makes one. */
export type Quantity = Brand<number, "Quantity">

export type DomainError =
  | { kind: "invalid-sku"; input: string }
  | { kind: "invalid-quantity"; input: number }
  | { kind: "insufficient-stock"; sku: Sku; requested: number; available: Quantity }

export function parseSku(input: string): Result<Sku, DomainError> {
  const sku = input.trim().toUpperCase()
  // The regex is the proof; the cast records it in the type. This is the only place a Sku is made.
  return /^[A-Z]{3}-\d{4}$/.test(sku) ? ok(sku as Sku) : err({ kind: "invalid-sku", input })
}

export function parseQuantity(input: number): Result<Quantity, DomainError> {
  return Number.isInteger(input) && input >= 0 ? ok(input as Quantity) : err({ kind: "invalid-quantity", input })
}

type EventBase = { id: string; sku: Sku; at: Date }
export type StockEvent =
  | (EventBase & { type: "received"; qty: Quantity })
  | (EventBase & { type: "shipped"; qty: Quantity; orderId: string })
  | (EventBase & { type: "adjusted"; delta: number; reason: string })

export function applyEvent(onHand: Quantity, event: StockEvent): Result<Quantity, DomainError> {
  let change: number
  switch (event.type) {
    case "received":
      change = event.qty
      break
    case "shipped":
      change = -event.qty
      break
    case "adjusted":
      change = event.delta
      break
    default: {
      const unreachable: never = event
      throw new Error(`unknown event ${JSON.stringify(unreachable)}`)
    }
  }
  if (onHand + change < 0) {
    return err({ kind: "insufficient-stock", sku: event.sku, requested: -change, available: onHand })
  }
  return parseQuantity(onHand + change)
}

/** Folds one SKU's events, oldest first, into the units on hand. Starts from 0. */
export function stockLevel(events: readonly StockEvent[]): Result<Quantity, DomainError> {
  let level: Result<Quantity, DomainError> = parseQuantity(0)
  for (const event of events) {
    if (!level.ok) return level
    level = applyEvent(level.value, event)
  }
  return level
}
