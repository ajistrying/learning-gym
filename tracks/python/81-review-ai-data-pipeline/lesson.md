# Code review: an AI-generated data pipeline

This module is a new exercise shape: you don't write the code, you **review** it. `pr.py` is the code
of a pull request. Your job is the review a strong senior engineer would leave: find what must not
ship, rank it honestly, and say how to fix it. Reviewing AI-generated code is now a daily job and a
common interview format ("here's a PR, you have 30 minutes, talk me through your review").

## The pull request

> **ANL-88: nightly engagement rollup** (author: Priya, with an AI coding assistant)
>
> Adds `pipeline/rollup.py`. Every night at 00:30 UTC the job reads yesterday's event export (CSV,
> ~2M rows, timestamps with offsets from clients all over the world), and writes one row per account
> per **UTC day**: plan, distinct active users, event count. The rows feed the customer-health
> dashboard and the usage-based billing preview, so the numbers are customer-visible.
>
> `rollup(start, end)` is also used for backfills (`end` inclusive), e.g. the last 30 days for ~2,000
> accounts. Plan comes from the accounts service (HTTP, ~40 ms per call).
>
> "Most of this was generated from the ticket; I read through it and it looks right. Unit tests pass
> (`test_rollup_three_days` builds 3 events for one account and checks one row)."

It's a new file, so there's no old version to diff against. The whole of `pr.py` is the change.

## How to review (the method for this whole module)

1. **Read the description first.** It's the spec you review against: what's promised (UTC days,
   `end` inclusive, a nightly run for one day, the volumes). Most real bugs are gaps between the
   description and the code.
2. **Risk-first pass.** Before reading line by line, ask what would hurt most: wrong numbers a
   customer sees or gets billed for, data loss, security, cost, things that only break in production.
   Read the main path end to end (here: `run_daily` -> `parse_events` -> `rollup`) with real inputs in
   your head: a single-day run, two accounts, an event at 23:50 in New York.
3. **Correctness pass.** Edge cases, error handling (what happens to a bad row?), time and time zones,
   state that outlives a call, loops that do I/O.
4. **Design pass.** Names, structure, testability, whether the tests prove what the PR claims.
5. **Nits last**, clearly labelled, and few of them.

AI-generated code needs this more, not less: it's fluent and well-formatted, so it *looks* reviewed.
Its typical failures are plausible defaults (`seen=set()`), broad `except`, local-time helpers, and
loops that call services, exactly the things a skim misses.

### Severity

| severity | meaning | example |
|---|---|---|
| **blocker** | must not merge: wrong results on the main path, data loss, a security hole, a broken contract, runaway cost | the report is empty every night |
| **major** | a real bug or a problem that will hurt soon; fix before merge unless there's an agreed follow-up | an N+1 that makes backfills take an hour |
| **minor** | real but small; worth fixing, doesn't block | a confusing default |
| **nit** | taste or style; prefix with "nit:" | an unused import |

Calibrate honestly. Calling everything a blocker trains people to ignore you; calling a billing bug a
nit is worse.

### An actionable comment

Say **what** is wrong, **why it matters** (the concrete failure: who sees what, when), and **a fix**:

> `range((end - start).days)` excludes `end`, but the docstring says inclusive; with start == end
> the nightly run returns nothing. Suggest `+ 1` and a single-day test.

Tone: comment on the code, not the person ("this drops rows", not "you forgot"). Ask when you're
unsure ("does the accounts service have a batch endpoint?"). Acknowledge what's good when it is.

## Your task

Edit `exercise.py`: fill `REVIEW` with `Comment(line, severity, note)` entries, where `line` is a
line number in `pr.py` (any line inside the problem code) and `note` is your actionable comment.
Don't edit `pr.py` or `review.py`; they're read-only (a test checks `pr.py` is unchanged).

`pr.py` has **8 planted issues**: 2 blockers and 6 others, from a timezone slip to an unused import.
Aim for a 20-25 minute review, as in an interview.

### How it's graded (same for every exercise in this module)

- Every planted **blocker** must be found: a comment on a line inside it, with severity at least the
  planted one.
- At least **70%** of the other planted issues must be found the same way (rating a major as a nit
  doesn't count; rating a minor as major does).
- At most as many comments as there are planted issues may point at lines with no planted issue, so
  commenting on every line fails. A real issue the key doesn't know about costs you nothing until you
  exceed that limit.
- Each note must be 15+ characters. The grader only checks the length, so the content is on you: after
  you pass, compare your notes with the reference review (`solution.py` in the track folder; the
  follow-up lists every issue).

A miss is reported by vague area ("area: calls to the accounts service"), never by line. If you
commented in the right place with too low a severity, the message says so.

## How this connects

The bug hunts (57-62) trained the same eye from the other side: there you had a symptom and searched
for the cause; here there's no symptom yet, and your review is what stops one from ever happening.
The mutable default is 57's bug, the timezone slip is 62's family. The refactoring reps (38-49) are
the design pass in slow motion.
