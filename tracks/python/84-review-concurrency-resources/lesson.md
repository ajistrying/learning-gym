# Code review: concurrency and resources

## The pull request

> **HOOK-77: multi-threaded webhook dispatcher** (author: Sam, platform team)
>
> The single-threaded sender fell behind at peak: deliveries arrived minutes late. This PR runs 16
> worker threads off a queue.
>
> - Customers' systems act on every delivery (most of them create a shipment per `order.paid`), so
>   **a duplicate delivery means a duplicate shipment**. Each event has a stable `event_id`; we promise
>   not to deliver the same event twice.
> - After last month's outage a customer asked us, politely, to stop hammering their endpoint while it
>   was down: the old sender retried in a tight loop.
> - `replay_file` re-enqueues a JSONL dump after an outage (the last one was 1.2M deliveries).
> - Ops reads `stats()` on the dashboard and the audit log for disputes ("did you send event X?").
>
> "Load-tested with a fake sender at 2k deliveries/s for a minute, no errors. I added a lock for the
> stats."

The whole of `pr.py` is new (it replaces the old sender, which isn't shown).

## How to review concurrent code

Use the method from 81 (description first, risk-first, correctness, design, nits). Concurrency bugs
don't show in a one-minute load test with a happy fake, so review them by reasoning:

1. **Shared mutable state.** List every attribute more than one thread touches. For each: which
   accesses hold the lock? A lock that guards the read but not the writes guards nothing.
2. **Check-then-act.** `if x not in d: ... d[x] = ...` is two steps; another thread can run between
   them, and here a whole HTTP request sits in between. `+=` on a dict entry is read-modify-write, not
   atomic, even with the GIL.
3. **Resources.** Every `open()` needs a `with` (or an owner that closes it). Every queue or cache
   needs a bound and a policy for when it's full. Ask "what does this hold after a week?"
4. **Failure behaviour.** When the downstream is failing, does this code back off (exponential, with
   jitter, capped) or multiply the load? Which errors are worth retrying at all?

A correctness promise the PR description makes (no duplicates, be gentle with failing endpoints)
that the code breaks is a **blocker**. Leaks and drift that will hurt in production are **major**;
slow leaks or inefficiencies in rare paths are **minor**. Note what's done right too: `stats()`
takes the lock, and the shutdown sentinels drain the queue in order.

## Your task

Fill `REVIEW` in `exercise.py` with `Comment(line, severity, note)` entries pointing at lines of
`pr.py`. `pr.py` has **7 planted issues: 2 blockers and 5 others**. Target 25 minutes.

Grading (same for all of this module): every blocker found at severity >= its planted one; 70% of the
others; at most 7 comments on lines with no planted issue; notes of 15+ characters. Misses are
reported by vague area. After you pass, compare your notes with the reference review (`solution.py`
in the track folder; the follow-up lists every issue).

## How this connects

The bug hunts (57-62) were state bugs you could reproduce; races usually can't be reproduced on
demand, which is why they're caught in review or not at all. Testing async code (75) and stateful
testing (76) are how you'd pin these down afterwards. The retry advice is the same as applied-ai 07's
retries for model calls.
