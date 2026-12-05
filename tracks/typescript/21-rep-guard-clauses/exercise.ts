// TODO(refactor): reviewExpense works, but every new rule means another level of nesting and
// another `else` far away from its `if`. Flatten it with guard clauses (see lesson.md).

export type Category = "travel" | "meals" | "equipment"
export type Expense = {
  amount: number
  category: Category
  hasReceipt: boolean
  submittedDaysAgo: number
  employeeActive: boolean
}

export function reviewExpense(e: Expense): string {
  let result: string
  if (e.employeeActive) {
    if (e.submittedDaysAgo <= 90) {
      if (e.amount > 0) {
        if (e.hasReceipt || e.amount < 25) {
          if (e.category === "meals" && e.amount > 75) {
            result = "rejected: meals over limit"
          } else {
            if (e.amount > 1000) {
              result = "needs manager approval"
            } else {
              result = "approved"
            }
          }
        } else {
          result = "rejected: receipt required"
        }
      } else {
        result = "rejected: invalid amount"
      }
    } else {
      result = "rejected: too old"
    }
  } else {
    result = "rejected: inactive employee"
  }
  return result
}
