export type Order = { customer: string; product: string; region: string; seller: string; units: number; unitPrice: number }
export type Ranking = [key: string, total: number][]

export function topBy<T>(items: Iterable<T>, keyOf: (item: T) => string, valueOf: (item: T) => number, n: number): Ranking {
  const totals = new Map<string, number>()
  for (const item of items) totals.set(keyOf(item), (totals.get(keyOf(item)) ?? 0) + valueOf(item))
  return [...totals].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, n)
}

const revenue = (o: Order) => o.units * o.unitPrice

export const topCustomersBySpend = (orders: readonly Order[], n: number) => topBy(orders, (o) => o.customer, revenue, n)
export const topProductsByUnits = (orders: readonly Order[], n: number) => topBy(orders, (o) => o.product, (o) => o.units, n)
export const topRegionsByRevenue = (orders: readonly Order[], n: number) => topBy(orders, (o) => o.region, revenue, n)
export const topSellersByOrders = (orders: readonly Order[], n: number) => topBy(orders, (o) => o.seller, () => 1, n)
