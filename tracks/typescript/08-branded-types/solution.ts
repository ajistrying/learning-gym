export type Brand<T, B extends string> = T & { readonly __brand: B }

export type UserId = Brand<string, "UserId">
export type OrderId = Brand<string, "OrderId">
export type Email = Brand<string, "Email">

export type Order = { id: OrderId; customer: UserId; total: number }

// The only places allowed to cast: each one checks the rule first.
export function userId(raw: string): UserId {
  if (!/^u_\w+$/.test(raw)) throw new Error(`invalid user id: ${raw}`)
  return raw as UserId
}

export function orderId(raw: string): OrderId {
  if (!/^o_\w+$/.test(raw)) throw new Error(`invalid order id: ${raw}`)
  return raw as OrderId
}

export function parseEmail(raw: string): Email | undefined {
  const email = raw.trim().toLowerCase()
  return /^[^@\s]+@[^@\s]+$/.test(email) ? (email as Email) : undefined
}

export function findOrdersFor(customer: UserId, orders: readonly Order[]): Order[] {
  return orders.filter((o) => o.customer === customer)
}
