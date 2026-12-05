// Amounts are integer cents.
export type Order = { subtotal: number; weightKg: number }

// Legacy: every new method means editing this switch, and any typo'd method name compiles.
// Refactor into a record of strategies (see lesson.md): export `ShippingStrategy`, `shipping`,
// derive `ShippingMethod` from `shipping`, and make the functions below use them.
export type ShippingMethod = string

export function shippingCost(order: Order, method: ShippingMethod): number {
  switch (method) {
    case "standard":
      return 500 + 100 * order.weightKg
    case "express":
      return 1500 + 200 * order.weightKg
    case "pickup":
      return 800
    default:
      throw new Error(`unknown method ${method}`)
  }
}

export function cheapestMethod(order: Order): ShippingMethod {
  throw new Error("not implemented")
}

export function freeOver(threshold: number, strategy: unknown): unknown {
  throw new Error("not implemented")
}
