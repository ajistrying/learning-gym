import { test } from "node:test"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { reviewExpense } from "./exercise.ts"
import type { Expense } from "./exercise.ts"

const ok: Expense = { amount: 40, category: "travel", hasReceipt: true, submittedDaysAgo: 3, employeeActive: true }

// Characterization table: recorded from the nested version. The refactor must not change any row.
const cases: [Partial<Expense>, string][] = [
  [{}, "approved"],
  [{ employeeActive: false, amount: -5 }, "rejected: inactive employee"],
  [{ submittedDaysAgo: 91 }, "rejected: too old"],
  [{ submittedDaysAgo: 90 }, "approved"],
  [{ amount: 0 }, "rejected: invalid amount"],
  [{ hasReceipt: false }, "rejected: receipt required"],
  [{ hasReceipt: false, amount: 24.99 }, "approved"],
  [{ category: "meals", amount: 76 }, "rejected: meals over limit"],
  [{ category: "meals", amount: 75 }, "approved"],
  [{ amount: 1000 }, "approved"],
  [{ amount: 1000.01 }, "needs manager approval"],
  [{ category: "meals", amount: 2000, hasReceipt: false }, "rejected: receipt required"],
]
for (const [patch, expected] of cases) {
  test(`pinned behaviour: ${JSON.stringify(patch)}`, () => {
    assert.equal(reviewExpense({ ...ok, ...patch }), expected)
  })
}

test("new rule: equipment over 500 needs IT approval (before the manager threshold)", () => {
  assert.equal(reviewExpense({ ...ok, category: "equipment", amount: 501 }), "needs IT approval")
  assert.equal(reviewExpense({ ...ok, category: "equipment", amount: 5000 }), "needs IT approval")
  assert.equal(reviewExpense({ ...ok, category: "equipment", amount: 500 }), "approved")
  assert.equal(reviewExpense({ ...ok, category: "travel", amount: 501 }), "approved")
})

const code = readFileSync("exercise.ts", "utf8")
  .replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, "")
  .replace(/(["'`])(?:\\.|(?!\1)[^\\])*\1/g, '""')

test("structure: no `else` left", () => {
  assert.doesNotMatch(code, /\belse\b/)
})

test("structure: braces nest at most 2 deep (function body + one block)", () => {
  let depth = 0
  let max = 0
  for (const ch of code) {
    if (ch === "{") max = Math.max(max, ++depth)
    else if (ch === "}") depth--
  }
  assert.ok(max <= 2, `max brace depth is ${max}`)
})
