# Code review: an LLM triage agent

**PR #93: "LLM ticket triage agent"**

> First step toward automating tier-1 support. For each new ticket, `triage` asks the model to
> classify it (category, priority) and, for billing tickets, to propose a refund. The model can call
> `lookup_order` to check an order first. Refunds up to $50 go out automatically, per the support
> policy. `draftReply` streams a suggested reply into the agent console.
>
> Tried on 20 real tickets from last week: classifications looked right, refunds were sensible.
> Logging is verbose for now so we can debug prompts in production.
>
> _Author: a backend engineer, first LLM feature. `LlmClient` wraps the provider SDK._

The change is in `pr.ts` (read-only). `LlmClient` and `Backend` are the team's existing wrappers.

## How to review an LLM integration

Same method as any review (description, risk-first pass, correctness, design, nits; see TS 56), with
a different threat model. Three questions find most of the risk:

1. **Who can write into the prompt?** Anything a customer wrote is untrusted input. Where does it go,
   and could it be read as instructions? The system prompt is the most trusted slot.
2. **What does the code do with the model's output?** The model is a nondeterministic, steerable
   client. Its output needs the same validation as an HTTP request body, and any action it triggers
   (money, email, deletion) needs limits enforced in code, not in prose.
3. **What does a bad day cost?** A slow provider, a model that never stops calling tools, a stream
   that dies halfway: is there a timeout, a step cap, a budget, an honest error?

And the usual data question: what ends up in logs? Prompts carry customer data, and clients carry keys.

"Tried on 20 tickets" tests the happy path with cooperative input. Nobody tried a hostile one.

Severity: **blocker** (security, money, leaked secrets), **major** (real failure under realistic
conditions, unbounded cost), **minor** (follow-up), **nit** (taste). Each note: what's wrong, the
concrete failure, the fix.

## Your task

Write your review in `exercise.ts` (`{ line, severity, note }` per issue, lines of `pr.ts`). To pass:
every planted blocker flagged at `blocker`, about 70% of the rest at or above their minimum severity,
few comments on lines with no issue, notes of at least 15 characters. Misses are reported by area.

## How this connects

The applied-AI track builds these integrations for real (tool loops, structured output, evals); this
is the reviewer's side of the same code. TS 06 (parse, don't validate) is the fix for the model-output
issue, TS 36 (retry with backoff) and TS 37 (task pool) for the cost and reliability ones. The bug
hunts (TS 38-42) are the single-bug version of this skill.
