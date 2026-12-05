// TODO(refactor): three leaderboard functions for the sales dashboard, each a copy-paste of the
// same total-sort-slice loop. Extract one generic helper and make each report a one-liner
// (see lesson.md).

export type Order = { customer: string; product: string; region: string; seller: string; units: number; unitPrice: number }
export type Ranking = [key: string, total: number][]

export function topCustomersBySpend(orders: readonly Order[], n: number): Ranking {
  const totals = new Map<string, number>()
  for (const o of orders) {
    totals.set(o.customer, (totals.get(o.customer) ?? 0) + o.units * o.unitPrice)
  }
  const rows = [...totals.entries()]
  rows.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
  return rows.slice(0, n)
}

export function topProductsByUnits(orders: readonly Order[], n: number): Ranking {
  const totals = new Map<string, number>()
  for (const o of orders) {
    totals.set(o.product, (totals.get(o.product) ?? 0) + o.units)
  }
  const rows = [...totals.entries()]
  rows.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
  return rows.slice(0, n)
}

export function topRegionsByRevenue(orders: readonly Order[], n: number): Ranking {
  const totals = new Map<string, number>()
  for (const o of orders) {
    totals.set(o.region, (totals.get(o.region) ?? 0) + o.units * o.unitPrice)
  }
  const rows = [...totals.entries()]
  rows.sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
  return rows.slice(0, n)
}
