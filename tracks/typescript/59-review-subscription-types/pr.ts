// PR #341: subscriptions: plan changes with proration, cleaner cancel API
// Read-only: this is the change under review. Comment on it in exercise.ts.
// This file is the public entry point of the @acme/billing package.

export type Plan = { id: string; name: string; priceCents: number }

export const PLANS: Record<string, Plan> = {
  basic: { id: "basic", name: "Basic", priceCents: 900 },
  pro: { id: "pro", name: "Pro", priceCents: 2900 },
}

export type Subscription = {
  id: string
  customerId: string
  planId: string
  status: string // "trialing" | "active" | "past_due" | "canceled"
  periodStart: Date
  periodEnd: Date
  cancelReason?: string
}

const store = new Map<string, Subscription>()

export function getStore(): Map<string, Subscription> {
  return store
}

export function create(customerId: string, plan: Plan, trial: boolean, annual: boolean): Subscription {
  const start = new Date()
  const days = annual ? 365 : 30
  const sub: Subscription = {
    id: `sub_${store.size + 1}`,
    customerId,
    planId: plan.id,
    status: trial ? "trialing" : "active",
    periodStart: start,
    periodEnd: new Date(start.getTime() + days * 86_400_000),
  }
  store.set(sub.id, sub)
  return sub
}

// Applies a percentage discount to the plan for this customer.
export function applyDiscount(plan: Plan, percent: number): Plan {
  plan.priceCents = Math.round(plan.priceCents * (1 - percent / 100))
  return plan
}

// Credit for the unused part of the current period when switching plans, in cents.
export function prorate(sub: Subscription, newPlan: Plan, now: Date): number {
  const old = PLANS[sub.planId]
  if (!old) return 0
  const d = (sub.periodEnd.getTime() - now.getTime()) / 86_400_000
  const total = (sub.periodEnd.getTime() - sub.periodStart.getTime()) / 86_400_000
  return Math.round((newPlan.priceCents - old.priceCents) * (d / total))
}

export function changePlan(id: string, newPlan: Plan, now: Date = new Date()): number {
  const sub = store.get(id)
  if (!sub) throw new Error(`no subscription ${id}`)
  const charge = prorate(sub, newPlan, now)
  sub.planId = newPlan.id
  return charge
}

// Was: export function cancelSubscription(id: string): void
export function cancel(id: string, reason: string, immediately: boolean): void {
  const sub = store.get(id)
  if (!sub) return
  sub.status = "cancelled"
  sub.cancelReason = reason
  if (immediately) sub.periodEnd = new Date()
}

export function isActive(sub: Subscription): boolean {
  return sub.status === "active" || sub.status === "trialing"
}

// True if the customer may still get a refund for this subscription.
export function checkRefund(sub: Subscription, now: Date = new Date()): boolean {
  const ok = sub.status !== "canceled" && now.getTime() - sub.periodStart.getTime() < 14 * 86_400_000
  if (!ok) sub.status = "past_due"
  return ok
}
