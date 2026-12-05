// Sales report export (legacy). One function parses a stringly-typed options spec, filters, groups,
// sorts, accumulates totals and formats output, all interleaved. Adding a JSON format today means
// a third branch in every one of those places. See the lesson for the target design.

export type Order = {
  id: string
  date: string // "YYYY-MM-DD"
  region: string
  product: string
  quantity: number
  unitPriceCents: number
  status: "paid" | "pending" | "refunded"
}

/** `options` looks like "format=text;groupBy=month;sort=revenue;total=yes". */
export function exportReport(orders: Order[], options: string): string {
  const opts: any = {}
  for (const part of options.split(";")) {
    if (!part.trim()) continue
    const [k, v] = part.split("=")
    opts[(k ?? "").trim()] = v?.trim()
  }
  const format = opts.format || "csv"
  const groupBy = opts.groupBy || "region"
  if (format !== "csv" && format !== "text") throw new Error(`unknown format: ${format}`)
  if (!["region", "product", "month"].includes(groupBy)) throw new Error(`unknown groupBy: ${groupBy}`)

  let out =
    format === "csv"
      ? "group,orders,units,revenue\n"
      : "GROUP".padEnd(12) + "ORDERS".padStart(8) + "UNITS".padStart(8) + "REVENUE".padStart(12) + "\n"

  const groups: any = {}
  const keys: string[] = []
  for (const o of orders) {
    if (o.status !== "paid") continue
    const key = groupBy === "month" ? o.date.slice(0, 7) : (o as any)[groupBy]
    if (!groups[key]) {
      groups[key] = { orders: 0, units: 0, revenue: 0 }
      keys.push(key)
    }
    groups[key].orders++
    groups[key].units += o.quantity
    groups[key].revenue += o.quantity * o.unitPriceCents
  }
  if (opts.sort === "revenue") keys.sort((a, b) => groups[b].revenue - groups[a].revenue || (a < b ? -1 : 1))
  else keys.sort()

  let totalOrders = 0
  let totalUnits = 0
  let totalRevenue = 0
  for (const k of keys) {
    const g = groups[k]
    totalOrders += g.orders
    totalUnits += g.units
    totalRevenue += g.revenue
    if (format === "csv") {
      const cell = /[",]/.test(k) ? `"${k.replace(/"/g, '""')}"` : k
      out += `${cell},${g.orders},${g.units},${(g.revenue / 100).toFixed(2)}\n`
    } else {
      out +=
        k.padEnd(12) + String(g.orders).padStart(8) + String(g.units).padStart(8) +
        (g.revenue / 100).toFixed(2).padStart(12) + "\n"
    }
  }

  if (opts.total === "yes") {
    if (format === "csv") {
      out += `TOTAL,${totalOrders},${totalUnits},${(totalRevenue / 100).toFixed(2)}\n`
    } else {
      out += "-".repeat(40) + "\n"
      out +=
        "TOTAL".padEnd(12) + String(totalOrders).padStart(8) + String(totalUnits).padStart(8) +
        (totalRevenue / 100).toFixed(2).padStart(12) + "\n"
    }
  }
  return out
}

// ---------------------------------------------------------------------------------------------
// TODO: the target design. Split into parse -> compute -> render; keep exportReport's behaviour.

export type Format = "csv" | "text" | "json"
export type GroupBy = "region" | "product" | "month"
export type SortBy = "key" | "revenue"
export type ReportOptions = { format: Format; groupBy: GroupBy; sort: SortBy; includeTotal: boolean }

export type Totals = { orders: number; units: number; revenueCents: number }
export type ReportRow = Totals & { key: string }
export type Report = { groupBy: GroupBy; rows: ReportRow[]; total: Totals }

export function parseOptions(spec: string): ReportOptions {
  throw new Error("not implemented")
}

export function buildReport(orders: readonly Order[], options: Pick<ReportOptions, "groupBy" | "sort">): Report {
  throw new Error("not implemented")
}

export function render(report: Report, options: Pick<ReportOptions, "format" | "includeTotal">): string {
  throw new Error("not implemented")
}
