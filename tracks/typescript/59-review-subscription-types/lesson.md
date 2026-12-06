# Code review: subscription API design

**PR #341: "subscriptions: plan changes with proration, cleaner cancel API"**

> - Adds `changePlan` with proration (`prorate` returns the amount to charge, negative for a credit).
> - Adds `applyDiscount` for the sales team's promo codes.
> - Cleans up cancellation: `cancelSubscription(id)` becomes `cancel(id, reason, immediately)` so we
>   can record why people leave and support immediate cancellation.
> - Adds `getStore()` so the admin tool can list subscriptions.
>
> No behaviour change for existing flows. No tests changed.
>
> _Author: a product engineer. `pr.ts` is the entry point of `@acme/billing`, which the checkout,
> admin and email services import._

The change is in `pr.ts` (read-only). The relevant part of the old version:

```ts
export function cancelSubscription(id: string): void {
  const sub = store.get(id)
  if (sub) sub.status = "canceled"
}
```

## How to review a design change

Same method (description, risk-first, correctness, design, nits; see TS 56). Here most of the risk
is in the shape of the API, so read it twice: once as the implementer, once as each consumer.

- **What breaks for existing callers?** Removed or renamed exports, new required parameters, changed
  meaning of a value. "No behaviour change" in a description is a claim to verify.
- **What can a caller get wrong?** Free-form strings where a union belongs, booleans whose meaning
  depends on position, internal state handed out, arguments that are silently mutated.
- **Do names tell the truth?** A function that reads like a question must not change anything.
- **Where's the safety net?** New money logic with no tests is a comment, even if the code is right.

Design comments need the fix spelled out even more than bug comments do, because "I'd do this
differently" is not actionable: show the type, the signature, or the migration path.

Severity: **blocker** (broken behaviour or broken consumers), **major** (a design that will cause
bugs), **minor** (follow-up), **nit** (taste).

## Your task

Write your review in `exercise.ts` (`{ line, severity, note }` per issue, lines of `pr.ts`). To pass:
every planted blocker flagged at `blocker`, about 70% of the rest at or above their minimum severity,
few comments on lines with no issue, notes of at least 15 characters. Misses are reported by area.

## How this connects

This is the type-design module (TS 01-13) read from the reviewer's side: discriminated unions (02),
readonly (05), state machines (12). The refactoring reps (TS 21-30) are the suggested fixes: magic
strings (22), options object for flag params (25), immutable updates (27). TS 14 (flags to unions)
is the same refactor as the status comment.
