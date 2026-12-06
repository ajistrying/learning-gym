// Reference review of PR #212. Risk first: security and data loss, then correctness, then design, then nits.
import type { Comment } from "./review.ts"

export const review: Comment[] = [
  {
    line: 73,
    severity: "blocker",
    note: "SQL injection: `sort` comes straight from the query string into ORDER BY (and `page` is unchecked, NaN gives `OFFSET NaN`). Whitelist the column (`const SORTS = { created_at: 'created_at', total: 'total_cents' }`), parse page as a positive int, and pass LIMIT/OFFSET as bound params.",
  },
  {
    line: 30,
    severity: "blocker",
    note: "The body is `any` and used unvalidated: missing `items` throws a 500, `qty: -3` or `qty: '2'` produces negative or NaN totals that get stored, and `customerId` is never checked. Parse at the boundary into a typed `CreateOrderInput` (zod/valibot or a hand-written guard) and answer 400 with the field errors.",
  },
  {
    line: 45,
    severity: "blocker",
    note: "`db.orders.insert(order)` is not awaited: we answer success before the row is written, a failed insert is lost (and becomes an unhandled rejection that can kill the process), and the catch below never sees it. `await` it. A lint rule (`@typescript-eslint/no-floating-promises`) would have caught this.",
  },
  {
    line: 49,
    severity: "major",
    note: "Returning `err.message` and `err.stack` to clients leaks internals (SQL, file paths, library versions). Log the error with a request id server-side; respond `{ error: 'internal error', requestId }`. Same at line 83.",
  },
  {
    line: 59,
    severity: "major",
    note: "Not found answers 200 with an error body, so clients and caches treat it as success. Use 404 here; and creation should be 201 (line 47), bad input 400 rather than the generic 500.",
  },
  {
    line: 78,
    severity: "major",
    note: "N+1 queries: one customer lookup per order, so a page of 50 is 51 round trips. Fetch the customers in one query (`WHERE id IN (...)`, or a JOIN in the list query) and map them by id.",
  },
  {
    line: 31,
    severity: "minor",
    note: "Logging the whole request body puts customer data into logs (retention, access, GDPR). Log the order id and item count instead, or drop the debug line.",
  },
  {
    line: 88,
    severity: "minor",
    note: "`toDto(row: any): any` turns off type checking for every response, and `Req.body: any` / `raw(): Promise<any[]>` spread it further. Type it `(row: OrderRow): OrderDto` and give `raw` a generic or `unknown[]`.",
  },
  {
    line: 98,
    severity: "nit",
    note: "Commented-out `legacyTotal` is dead code; git history keeps it. Please delete.",
  },
]
