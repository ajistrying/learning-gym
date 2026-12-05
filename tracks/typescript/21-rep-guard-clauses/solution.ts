export type Category = "travel" | "meals" | "equipment"
export type Expense = {
  amount: number
  category: Category
  hasReceipt: boolean
  submittedDaysAgo: number
  employeeActive: boolean
}

export function reviewExpense(e: Expense): string {
  if (!e.employeeActive) return "rejected: inactive employee"
  if (e.submittedDaysAgo > 90) return "rejected: too old"
  if (e.amount <= 0) return "rejected: invalid amount"
  if (!e.hasReceipt && e.amount >= 25) return "rejected: receipt required"
  if (e.category === "meals" && e.amount > 75) return "rejected: meals over limit"
  if (e.category === "equipment" && e.amount > 500) return "needs IT approval"
  if (e.amount > 1000) return "needs manager approval"
  return "approved"
}
