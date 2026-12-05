// Sales report export: parse options -> build a Report (numbers only) -> render it in one format.

export type Order = {
  id: string
  date: string // "YYYY-MM-DD"
  region: string
  product: string
  quantity: number
  unitPriceCents: number
  status: "paid" | "pending" | "refunded"
}

export type Format = "csv" | "text" | "json"
export type GroupBy = "region" | "product" | "month"
export type SortBy = "key" | "revenue"
export type ReportOptions = { format: Format; groupBy: GroupBy; sort: SortBy; includeTotal: boolean }

export type Totals = { orders: number; units: number; revenueCents: number }
export type ReportRow = Totals & { key: string }
export type Report = { groupBy: GroupBy; rows: ReportRow[]; total: Totals }

// ---- phase 1: parse the options string once, into a typed value --------------------------------

const FORMATS: readonly Format[] = ["csv", "text", "json"]
const GROUP_BYS: readonly GroupBy[] = ["region", "product", "month"]
const SORTS: readonly SortBy[] = ["key", "revenue"]

function oneOf<T extends string>(allowed: readonly T[], name: string, value: string | undefined, fallback: T): T {
  if (value === undefined) return fallback
  const found = allowed.find((a) => a === value)
  if (found === undefined) throw new Error(`unknown ${name}: ${value}`)
  return found
}

export function parseOptions(spec: string): ReportOptions {
  const raw = new Map<string, string>()
  for (const part of spec.split(";")) {
    if (!part.trim()) continue
    const [k = "", v = ""] = part.split("=")
    if (!["format", "groupBy", "sort", "total"].includes(k.trim())) throw new Error(`unknown option: ${k.trim()}`)
    raw.set(k.trim(), v.trim())
  }
  return {
    format: oneOf(FORMATS, "format", raw.get("format") || undefined, "csv"),
    groupBy: oneOf(GROUP_BYS, "groupBy", raw.get("groupBy") || undefined, "region"),
    sort: oneOf(SORTS, "sort", raw.get("sort") || undefined, "key"),
    includeTotal: oneOf(["yes", "no"], "total", raw.get("total") || undefined, "no") === "yes",
  }
}

// ---- phase 2: compute. Numbers in, numbers out; no strings formatted here ----------------------

const keyOf: Record<GroupBy, (o: Order) => string> = {
  region: (o) => o.region,
  product: (o) => o.product,
  month: (o) => o.date.slice(0, 7),
}

const byKey = (a: ReportRow, b: ReportRow) => (a.key < b.key ? -1 : a.key > b.key ? 1 : 0)
const comparators: Record<SortBy, (a: ReportRow, b: ReportRow) => number> = {
  key: byKey,
  revenue: (a, b) => b.revenueCents - a.revenueCents || byKey(a, b),
}

export function buildReport(orders: readonly Order[], { groupBy, sort }: Pick<ReportOptions, "groupBy" | "sort">): Report {
  const groups = new Map<string, ReportRow>()
  for (const o of orders) {
    if (o.status !== "paid") continue
    const key = keyOf[groupBy](o)
    const row = groups.get(key) ?? { key, orders: 0, units: 0, revenueCents: 0 }
    row.orders++
    row.units += o.quantity
    row.revenueCents += o.quantity * o.unitPriceCents
    groups.set(key, row)
  }
  const rows = [...groups.values()].sort(comparators[sort])
  const total: Totals = { orders: 0, units: 0, revenueCents: 0 }
  for (const r of rows) {
    total.orders += r.orders
    total.units += r.units
    total.revenueCents += r.revenueCents
  }
  return { groupBy, rows, total }
}

// ---- phase 3: render. One function per format; adding one touches nothing above ---------------

const money = (cents: number) => (cents / 100).toFixed(2)
const csvCell = (s: string) => (/[",]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s)

const renderers: Record<Format, (report: Report, includeTotal: boolean) => string> = {
  csv(report, includeTotal) {
    const line = (key: string, t: Totals) => `${csvCell(key)},${t.orders},${t.units},${money(t.revenueCents)}\n`
    let out = "group,orders,units,revenue\n"
    for (const r of report.rows) out += line(r.key, r)
    if (includeTotal) out += line("TOTAL", report.total)
    return out
  },

  text(report, includeTotal) {
    const line = (cells: [string, string, string, string]) =>
      cells[0].padEnd(12) + cells[1].padStart(8) + cells[2].padStart(8) + cells[3].padStart(12) + "\n"
    const values = (key: string, t: Totals) => line([key, String(t.orders), String(t.units), money(t.revenueCents)])
    let out = line(["GROUP", "ORDERS", "UNITS", "REVENUE"])
    for (const r of report.rows) out += values(r.key, r)
    if (includeTotal) out += "-".repeat(40) + "\n" + values("TOTAL", report.total)
    return out
  },

  json(report, includeTotal) {
    const { groupBy, rows, total } = report
    return JSON.stringify(includeTotal ? { groupBy, rows, total } : { groupBy, rows }, null, 2) + "\n"
  },
}

export function render(report: Report, { format, includeTotal }: Pick<ReportOptions, "format" | "includeTotal">): string {
  return renderers[format](report, includeTotal)
}

/** The old entry point, now a pipeline. `options` looks like "format=text;groupBy=month;sort=revenue;total=yes". */
export function exportReport(orders: Order[], options: string): string {
  const opts = parseOptions(options)
  return render(buildReport(orders, opts), opts)
}
