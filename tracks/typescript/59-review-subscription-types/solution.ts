// Reference review of PR #341. Risk first: broken behaviour and broken callers, then design, then polish.
import type { Comment } from "./review.ts"

export const review: Comment[] = [
  {
    line: 70,
    severity: "blocker",
    note: "Typo: cancel sets \"cancelled\" but everything else (the comment on `status`, checkRefund on line 81) uses \"canceled\", so a canceled subscription still counts as refundable. This is what `status: string` allows; with a union type it would not compile.",
  },
  {
    line: 67,
    severity: "blocker",
    note: "Breaking change in a published package: `cancelSubscription(id)` is gone and `cancel` needs two new required args, so every consumer breaks on upgrade. Keep `cancelSubscription` as a deprecated wrapper (`/** @deprecated */`) for a release, or bump the major version with a migration note.",
  },
  {
    line: 16,
    severity: "major",
    note: "Stringly-typed status: the valid values live in a comment. Use `type Status = \"trialing\" | \"active\" | \"past_due\" | \"canceled\"` so typos and impossible states fail to compile and switches can be exhaustive.",
  },
  {
    line: 45,
    severity: "major",
    note: "applyDiscount mutates the plan it's given, and callers pass the shared PLANS entries, so one customer's discount changes the price for everyone after. Return a new object: `return { ...plan, priceCents: ... }`, and make Plan/PLANS readonly.",
  },
  {
    line: 24,
    severity: "major",
    note: "getStore() hands out the internal mutable Map, so callers can bypass every rule (status changes, ids) and we can never swap the storage. Expose the operations you need (get, list) returning readonly copies.",
  },
  {
    line: 28,
    severity: "minor",
    note: "Boolean flag parameters: `create(c, plan, true, false)` and `cancel(id, r, true)` are unreadable at the call site and easy to swap. Use an options object (`{ trial, billing: 'annual' }`) or a union (`'monthly' | 'annual'`).",
  },
  {
    line: 80,
    severity: "minor",
    note: "checkRefund reads like a predicate but also sets status to past_due. Hidden side effects in a check surprise callers; split it into `isRefundable(sub, now)` and an explicit state change where that's intended.",
  },
  {
    line: 50,
    severity: "minor",
    note: "New money logic (prorate, changePlan) with no tests in this PR. Please add cases: upgrade, downgrade (negative = credit?), at period start/end, and a sub whose plan isn't in PLANS.",
  },
  {
    line: 53,
    severity: "nit",
    note: "`d` should say what it is (`daysLeft`), and 86_400_000 is repeated in three places; extract `const DAY_MS`.",
  },
]
