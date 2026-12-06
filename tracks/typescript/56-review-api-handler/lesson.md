# Code review: an AI-generated orders API

**PR #212: "orders API: bulk create + list with customer names"**

> Adds three handlers to the orders service: `POST /orders` (create an order from a list of
> SKUs and quantities, priced server-side), `GET /orders/:id`, and `GET /orders` (paged, sortable,
> with the customer's name on each row for the admin dashboard).
>
> Generated with an AI assistant from the ticket, then cleaned up by hand. Type-checks with `--strict`,
> happy path tested manually with curl. Would like this in before Friday's dashboard demo.
>
> _Author: a teammate two months into the codebase. Reviewers: you._

The change is in `pr.ts` (read-only). `Req`, `Res` and `Db` are thin stand-ins for the framework and
database client the service already uses.

## How to review

A review is a ranked list of risks with a fix for each, not a list of everything you would have
written differently.

1. **Read the description first.** What is this supposed to do, who calls it, what's the blast radius?
   "Before Friday" and "tested manually" tell you where to look hardest.
2. **Risk-first pass.** Before reading line by line, find the places where the change touches the
   outside world: input from clients, SQL, money, auth, logs, anything that leaves the process. That's
   where blockers live.
3. **Correctness pass.** Follow each path, including the unhappy ones. Every promise: who awaits it?
   Every `catch`: what does it hide, what does it expose? Every loop: how many I/O calls does it make?
4. **Design pass.** Types, naming, duplication, whether the abstraction fits.
5. **Nits last**, labelled as nits, so the author can tell them apart from what matters.

**Severity** (defined in `review.ts`):

| | meaning | example |
|---|---|---|
| blocker | must not merge: security hole, data loss, crash, wrong results | SQL injection |
| major | should fix before merge: real bug in an edge case, perf cliff | N+1 queries |
| minor | worth fixing, can be a follow-up | an `any` that hides types |
| nit | taste; the author may ignore it | dead code |

**An actionable comment** says what's wrong, why it matters (the concrete failure), and what to do
instead, ideally with the shape of the fix:

> ~~"This is insecure."~~
> "`sort` goes straight into ORDER BY, so `?sort=id;DROP TABLE orders` is SQL injection. Allow-list
> the column: `const SORTS = { created_at: "created_at", total: "total_cents" }`."

**Tone:** comment on the code, not the person ("this query" not "your query"); ask when you're unsure
("is `items` validated upstream?"); say what's good when it is. AI-generated code deserves the same
scrutiny as human code, aimed at different spots: it is fluent, compiles, and fails at the edges
(validation, error paths, concurrency, cost).

## Your task

Write your review in `exercise.ts`: one `Comment` per issue, `{ line, severity, note }`, with `line`
pointing into `pr.ts`. The grader has a set of planted issues; to pass:

- every planted **blocker** must be flagged near its line, at severity `blocker`;
- about 70% of the other issues must be flagged, at or above their minimum severity;
- at most a handful of comments may land on lines with no planted issue;
- every note must be at least 15 characters (write the real comment, as you would on GitHub).

If you miss something, the test names the *area*, not the line. Time yourself: 30 minutes is a
realistic slot for this in a review interview, where you'd also talk through the comments.

## How this connects

The bug hunts (TS 38-42) trained you to find one bug from its symptom; here there's no symptom, just
a diff. The refactoring reps (TS 21-30) are the "suggested fix" half of a review comment. TS 06
(parse, don't validate) is the fix for the boundary issues in this PR. Python equivalent: the Python
code review exercises (81-86).
