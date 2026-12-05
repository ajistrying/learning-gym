// Legacy shipping rules. Every caller looks like `shippingCost(2, "post", true, false, "")` and
// nobody remembers what `true, false` means. Some combinations make no sense (an "express" pickup,
// a courier to "world", an international parcel with zone "domestic") but they all compile.
//
// Refactor: same numbers out, but a signature that only accepts shipments that exist.

export function shippingCost(weightKg: number, method: string, express: boolean, international: boolean, zone: string): number {
  if (method === "pickup") return 0
  let cost = 0
  if (method === "post") {
    cost = 4 + weightKg * 1.5
    if (express) cost = cost * 2
  } else if (method === "courier") {
    if (international && zone !== "eu") throw new Error("courier does not ship outside the EU")
    cost = 12 + weightKg * 2
  } else {
    throw new Error("unknown shipping method: " + method)
  }
  if (international) {
    if (zone === "eu") cost = cost + 8
    else cost = cost + 20
  }
  return Math.round(cost * 100) / 100
}

export function deliveryDays(method: string, express: boolean, international: boolean, zone: string): number {
  if (method === "pickup") return 0
  if (method === "courier") return international ? 2 : 1
  let days = express ? 1 : 3
  if (international) {
    if (zone === "eu") days = days + 2
    else days = days + 7
  }
  return days
}
