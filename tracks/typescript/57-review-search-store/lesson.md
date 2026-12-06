# Code review: a typeahead search store

**PR #487: "framework-free search store for the new typeahead"**

> Replaces the old jQuery autocomplete with a small store any widget can subscribe to. Several widgets
> can share one store (header search, command palette, the "link a record" dialog). It caches
> results so repeated queries are instant, retries flaky requests, and re-runs the search when the tab
> regains focus or the network comes back. `groupByDay` builds the "Today / Yesterday / date" sections.
>
> Support staff switch between customer accounts with `switchAccount` without reloading the page.
>
> _Author: a senior frontend engineer. Tested in Chrome on a fast connection._

The change is in `pr.ts` (read-only). The old widget looked like this, for contrast:

```ts
// old: one request per keystroke, no cache, results replaced the list as they came in
$input.on("input", () => $.get(`/accounts/${accountId}/search`, { q: $input.val() }, render))
```

## How to review (recap)

Description first, then a risk-first pass, then correctness, design, nits. Severity: **blocker**
(wrong or leaked data, crash), **major** (real bug under realistic conditions, resource leak),
**minor** (follow-up), **nit** (taste). Each note: what's wrong, the concrete failure, the fix.
See TS 56 for the full method.

Front-end state code is where "tested on a fast connection" hides the most. For each piece of state,
ask what changes over time and what this code assumes stays fixed: responses arrive in any order,
components mount and unmount many times, a tab stays open for days, users live in other time zones.

## Your task

Write your review in `exercise.ts` (`{ line, severity, note }` per issue, lines of `pr.ts`). To pass:
every planted blocker flagged at `blocker`, about 70% of the rest at or above their minimum severity,
few comments on lines with no issue, notes of at least 15 characters. Misses are reported by area.

## How this connects

TS 34-37 (debounce, memoize-async, retry with backoff, task pool) are the fixes for half of these
comments; TS 35's cache had the same "what is the key?" question. TS 41 (truthiness) and TS 42
(shallow copy) are bug hunts in the same family as the in-place state mutation here. The refactoring
reps (TS 21-30), especially immutable updates (27), are the "suggested fix" half of a review.
