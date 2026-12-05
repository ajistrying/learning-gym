// Primitive obsession: three different kinds of id/address, all just `string`.
// Nothing stops findOrdersFor(order.id, orders) or an unchecked email. Fix it (see lesson.md).

export type UserId = string
export type OrderId = string
export type Email = string

export type Order = { id: OrderId; customer: UserId; total: number }

export function userId(raw: string): UserId {
  throw new Error("not implemented")
}

export function orderId(raw: string): OrderId {
  throw new Error("not implemented")
}

export function parseEmail(raw: string): Email | undefined {
  throw new Error("not implemented")
}

export function findOrdersFor(customer: UserId, orders: readonly Order[]): Order[] {
  throw new Error("not implemented")
}
