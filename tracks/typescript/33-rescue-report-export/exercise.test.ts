import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { buildReport, exportReport, parseOptions, render } from "./exercise.ts"
import type { Order, Report, ReportOptions } from "./exercise.ts"

const order = (id: string, date: string, region: string, product: string, quantity: number, unitPriceCents: number, status: Order["status"] = "paid"): Order =>
  ({ id, date, region, product, quantity, unitPriceCents, status })

const orders: Order[] = [
  order("o1", "2026-01-05", "north", "widget", 2, 1250),
  order("o2", "2026-01-20", "south", "gadget", 1, 9999),
  order("o3", "2026-02-02", "north", "gadget", 3, 9999),
  order("o4", "2026-02-14", "east", "widget", 10, 1250, "refunded"),
  order("o5", "2026-02-15", "south", "widget", 4, 1250),
  order("o6", "2026-02-28", "west, coast", "gizmo \"pro\"", 1, 500, "pending"),
  order("o7", "2026-03-01", "west, coast", "gizmo \"pro\"", 1, 500),
]

// ---- 1. characterization: exportReport's current output, byte for byte -----------------------

describe("exportReport (characterization)", () => {
  test("defaults: csv grouped by region, sorted by key, paid orders only", () => {
    assert.equal(
      exportReport(orders, ""),
      "group,orders,units,revenue\n" +
        "north,2,5,324.97\n" +
        "south,2,5,149.99\n" +
        "\"west, coast\",1,1,5.00\n",
    )
  })

  test("csv by product, sorted by revenue, with total; quotes are escaped", () => {
    assert.equal(
      exportReport(orders, "format=csv; groupBy=product; sort=revenue; total=yes"),
      "group,orders,units,revenue\n" +
        "gadget,2,4,399.96\n" +
        "widget,2,6,75.00\n" +
        "\"gizmo \"\"pro\"\"\",1,1,5.00\n" +
        "TOTAL,5,11,479.96\n",
    )
  })

  test("text by month with total", () => {
    assert.equal(
      exportReport(orders, "format=text;groupBy=month;total=yes"),
      [
        "GROUP         ORDERS   UNITS     REVENUE",
        "2026-01            2       3      124.99",
        "2026-02            2       7      349.97",
        "2026-03            1       1        5.00",
        "----------------------------------------",
        "TOTAL              5      11      479.96",
        "",
      ].join("\n"),
    )
  })

  test("no paid orders: header only", () => {
    assert.equal(exportReport([], "format=text"), "GROUP         ORDERS   UNITS     REVENUE\n")
  })

  test("unknown format or groupBy throws", () => {
    assert.throws(() => exportReport(orders, "format=xml"), { message: "unknown format: xml" })
    assert.throws(() => exportReport(orders, "groupBy=day"), { message: "unknown groupBy: day" })
  })
})

// ---- 2. phase 1: typed options ------------------------------------------------------------------

describe("parseOptions", () => {
  test("fills defaults and converts total=yes to a boolean", () => {
    assert.deepEqual(parseOptions(""), { format: "csv", groupBy: "region", sort: "key", includeTotal: false })
    assert.deepEqual(parseOptions(" format=json ;groupBy=month;sort=revenue;total=yes;"), {
      format: "json", groupBy: "month", sort: "revenue", includeTotal: true,
    })
  })

  test("rejects the typos the stringly version silently ignored", () => {
    assert.throws(() => parseOptions("sort=revenu"), { message: "unknown sort: revenu" })
    assert.throws(() => parseOptions("total=true"), { message: "unknown total: true" })
    assert.throws(() => parseOptions("grupBy=month"), { message: "unknown option: grupBy" })
  })
})

// ---- 3. phase 2: compute, numbers only ---------------------------------------------------------

describe("buildReport", () => {
  test("groups paid orders into numeric rows and a total", () => {
    assert.deepEqual(buildReport(orders, { groupBy: "region", sort: "revenue" }), {
      groupBy: "region",
      rows: [
        { key: "north", orders: 2, units: 5, revenueCents: 32497 },
        { key: "south", orders: 2, units: 5, revenueCents: 14999 },
        { key: "west, coast", orders: 1, units: 1, revenueCents: 500 },
      ],
      total: { orders: 5, units: 11, revenueCents: 47996 },
    })
  })

  test("revenue ties fall back to key order", () => {
    const tied = [order("a", "2026-01-01", "b", "p", 1, 100), order("b", "2026-01-01", "a", "p", 1, 100)]
    assert.deepEqual(buildReport(tied, { groupBy: "region", sort: "revenue" }).rows.map((r) => r.key), ["a", "b"])
  })

  test("doesn't mutate its input", () => {
    const copy = structuredClone(orders)
    buildReport(orders, { groupBy: "month", sort: "key" })
    assert.deepEqual(orders, copy)
  })
})

// ---- 4. phase 3: render, including the new format ----------------------------------------------

describe("render", () => {
  const report: Report = {
    groupBy: "product",
    rows: [{ key: "widget", orders: 1, units: 2, revenueCents: 2500 }],
    total: { orders: 1, units: 2, revenueCents: 2500 },
  }

  test("renders a Report built anywhere (no orders needed)", () => {
    assert.equal(render(report, { format: "csv", includeTotal: false }), "group,orders,units,revenue\nwidget,1,2,25.00\n")
  })

  test("json: the report as data, total only when asked", () => {
    const withTotal = render(report, { format: "json", includeTotal: true })
    assert.deepEqual(JSON.parse(withTotal), report)
    assert.ok(withTotal.endsWith("}\n"))
    assert.deepEqual(JSON.parse(render(report, { format: "json", includeTotal: false })), { groupBy: "product", rows: report.rows })
  })

  test("json through the old entry point", () => {
    const parsed = JSON.parse(exportReport(orders, "format=json;groupBy=month;sort=revenue"))
    assert.deepEqual(parsed.rows.map((r: { key: string }) => r.key), ["2026-02", "2026-01", "2026-03"])
    assert.equal(parsed.total, undefined)
  })
})

describe("structure", () => {
  test("no `any` left", () => {
    const src = readFileSync(new URL("./exercise.ts", import.meta.url), "utf8")
    assert.doesNotMatch(src, /\bany\b(?!\()/, "type the options and the groups")
  })
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests(opts: ReportOptions, report: Report) {
  // @ts-expect-error formats are a closed set
  render(report, { format: "xml", includeTotal: true })
  // @ts-expect-error includeTotal is a boolean, not "yes"
  render(report, { format: "csv", includeTotal: "yes" })
  // @ts-expect-error buildReport only needs groupBy and sort, but those must be valid
  buildReport([], { groupBy: "day", sort: "key" })
  return opts
}
