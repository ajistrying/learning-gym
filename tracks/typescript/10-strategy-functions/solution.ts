// Amounts are integer cents.
export type Order = { subtotal: number; weightKg: number }

export type ShippingStrategy = (order: Order) => number

export const shipping = {
  standard: (order) => 500 + 100 * order.weightKg,
  express: (order) => 1500 + 200 * order.weightKg,
  pickup: (_order) => 800, // keep the parameter: satisfies preserves the exact arity
} satisfies Record<string, ShippingStrategy>

export type ShippingMethod = keyof typeof shipping

export function shippingCost(order: Order, method: ShippingMethod): number {
  return shipping[method](order)
}

export function cheapestMethod(order: Order): ShippingMethod {
  const methods = Object.keys(shipping) as ShippingMethod[] // Object.keys is typed string[] on purpose
  let best: ShippingMethod = "standard"
  for (const method of methods) {
    if (shippingCost(order, method) < shippingCost(order, best)) best = method
  }
  return best
}

export function freeOver(threshold: number, strategy: ShippingStrategy): ShippingStrategy {
  return (order) => (order.subtotal >= threshold ? 0 : strategy(order))
}
