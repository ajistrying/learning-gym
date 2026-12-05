// The "bag of optionals" order. Every field might be missing, every function re-checks `status`,
// and nothing stops you from shipping an unpaid order. Replace it with one type per state.
export type Order = {
  status: "draft" | "placed" | "paid" | "shipped" | "cancelled"
  items: string[]
  placedAt?: Date
  paymentId?: string
  trackingNo?: string
  reason?: string
}

export function newOrder(): Order {
  throw new Error("not implemented")
}

export function addItem(order: Order, item: string): Order {
  throw new Error("not implemented")
}

export function place(order: Order, at: Date): Order {
  throw new Error("not implemented")
}

export function pay(order: Order, paymentId: string): Order {
  throw new Error("not implemented")
}

export function ship(order: Order, trackingNo: string): Order {
  throw new Error("not implemented")
}

export function cancel(order: Order, reason: string): Order {
  throw new Error("not implemented")
}

export function describe(order: Order): string {
  throw new Error("not implemented")
}
