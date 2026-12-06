// Reference review of PR #487. Risk first: wrong or leaked data, then correctness under real timing, then design.
import type { Comment } from "./review.ts"

export const review: Comment[] = [
  {
    line: 18,
    severity: "blocker",
    note: "The cache is module-global and keyed by `query` only, but results depend on the account. After `switchAccount` (or with two stores on the page) a cached query shows another account's results: a data leak. Key by `${accountId}:${query}` and own the cache per store, clearing it on account switch.",
  },
  {
    line: 64,
    severity: "major",
    note: "Race: typing 'ab' then 'abc' fires two requests; if 'ab' resolves last its hits overwrite the newer results. Track a request id (or AbortController) and ignore responses whose query isn't the latest: `const id = ++this.#seq; ...; if (id !== this.#seq) return`.",
  },
  {
    line: 42,
    severity: "major",
    note: "Each subscribe adds two window listeners that the returned unsubscribe never removes, so every mount leaks listeners (and a search per focus per mounted widget, ever). Keep the handler references and call `removeEventListener` in the unsubscribe, or register once in the store.",
  },
  {
    line: 65,
    severity: "major",
    note: "The cache never evicts: one entry per distinct keystroke prefix for the life of the tab. Bound it (small LRU via Map insertion order, e.g. 100 entries) and add a TTL so results don't go stale forever.",
  },
  {
    line: 77,
    severity: "major",
    note: "Retries 5 times back to back with no delay, on every error including 4xx: a flaky backend gets hammered by every keystroke of every user. Retry only network errors/5xx/429, with exponential backoff plus jitter, and stop when the query is superseded.",
  },
  {
    line: 98,
    severity: "minor",
    note: "`createdAt.slice(0, 10)` and `toISOString()` give the UTC date, so for a user in UTC-5 something from 8pm yesterday shows under 'Today'. Compare local calendar days (`toLocaleDateString` with the user's time zone, or Temporal.PlainDate) and add a test pinned to a non-UTC zone.",
  },
  {
    line: 51,
    severity: "minor",
    note: "State is mutated in place and the same object is emitted every time, so a subscriber that compares `prev !== next` (or stores the state) never sees a change. Replace it immutably: `this.#state = { ...this.#state, query, loading: true }`.",
  },
  {
    line: 95,
    severity: "nit",
    note: "Magic numbers: name `86_400_000` (DAY_MS) and the retry count 5 on line 77 (MAX_ATTEMPTS).",
  },
]
