# Legacy rescue: the report that does everything in one pass

`exportReport` in `exercise.ts` turns orders into a CSV or text report. Read it and notice how the
concerns are braided together:

- **Stringly-typed options.** `"format=text;groupBy=month;sort=revenue;total=yes"` is parsed into an
  `any` bag. `sort=revenu` or `total=true` are silently ignored; nothing tells a caller what's valid.
- **Computing and formatting in the same loop.** Totals are accumulated *while* CSV lines are written,
  so you can't get the numbers without a string, or test the grouping without parsing output.
- **Format branches everywhere.** `if (format === "csv")` appears in the header, the rows and the
  total. A new format means editing all three, plus the validation.

**Split Phase** (Fowler) is the fix: when code does two things in sequence, separate them with an
explicit intermediate data structure. Here there are three phases:

1. **parse** `string -> ReportOptions`: a typed record with literal unions (`format: "csv" | "text" | "json"`)
   and a real `boolean` for the total. Invalid values fail here, loudly.
2. **compute** `Order[] -> Report`: rows of numbers (`revenueCents`, not `"12.50"`) plus a total.
   Pure, easy to test, reusable by any consumer (an API, a chart).
3. **render** `Report -> string`: one small function per format, chosen from a
   `Record<Format, Renderer>`. TypeScript then refuses to compile until every format has a renderer
   (that's how you know you're done when adding one).

`exportReport(orders, spec)` stays as the old entry point and becomes three lines.

**Workflow.** The characterization tests pin the current output byte for byte (alignment, quoting
of `"west, coast"`, sort ties). Extract `parseOptions` first, then `buildReport`, then the renderers,
running the tests after each step. Only then add JSON: one entry in the renderer table.

## Your task

The bottom of `exercise.ts` declares the types. Implement and export:

- `parseOptions(spec)`: keys `format` (default `csv`), `groupBy` (`region`), `sort` (`key`; `revenue`
  sorts by revenue descending, ties by key), `total` (`yes`/`no`, default `no`, becomes `includeTotal`).
  Empty parts and empty values use the default. Errors: `unknown option: <key>` and `unknown <key>: <value>`.
- `buildReport(orders, { groupBy, sort })`: paid orders only; `month` groups by `YYYY-MM`.
- `render(report, { format, includeTotal })`: `csv` and `text` exactly as today; new `json` is
  `JSON.stringify({ groupBy, rows, total? }, null, 2) + "\n"` with `total` only when `includeTotal`.
- `exportReport(orders, spec)` keeps its output for `csv`/`text`, and supports `format=json`.
- No `any` left in the file.

## How this connects

- **python/29-functional-core-shell**: compute is the pure core; parse and render are the shell.
- **python/16-kata-primitive-obsession** and **TS 14 (flags to unions)**: the options string is
  primitive obsession; literal unions are the cure.
- **TS 10 (strategy functions)**: the renderer table is the Strategy pattern as a record of functions.
