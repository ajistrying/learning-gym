# Code review: an LLM feature PR

## The pull request

> **SUP-301: auto-triage new support tickets with Claude** (author: Dana, full-stack; first LLM feature
> on the team)
>
> When a ticket is created, a worker calls `triage(client, billing, ticket)`. Claude drafts a reply
> (an agent approves it before sending), picks a category, and **may issue a refund of up to $20 for
> billing errors**, automatically, so customers with a double charge get their money back in
> seconds. Bigger refunds go to a human.
>
> - Volume: ~3,000 tickets/day; workers handle one ticket at a time each.
> - Data policy (from the security review of the vendor): "send third-party models only the data the
>   task needs; never card data, contact details or addresses."
> - Tested with 20 real (anonymized) tickets in a notebook; replies looked great, refunds were right.
>
> "The prompt carries the policy, and Claude follows it well. I put everything in the system prompt
> so the model has full context."

The whole of `pr.py` is new. `client` is a real `anthropic.Anthropic()` client; `billing.refund`
moves real money.

## How to review an LLM feature

Use the method from 81 (description first, risk-first, correctness, design, nits). For code that
calls a model, the risk-first pass has its own checklist:

1. **Where does untrusted text enter the prompt, and with what authority?** Customer text is data,
   not instructions. Text in the system prompt is treated as the operator speaking. Prompt injection
   is not a bug you fix with a better prompt; you contain it.
2. **What can the model's output cause?** Treat it like user input: parse it, validate it against a
   schema and the business rules, and enforce limits in code before any side effect (money, email,
   database writes, tool calls). "The prompt says up to $20" is a hope, not a control.
3. **Cost and liveness.** Every call costs money and time: are retries bounded and selective, is there
   a timeout, is `max_tokens` sized to the answer? What does one poisoned ticket cost at 3,000/day?
4. **Data.** What personal data goes to the provider, and what ends up in your logs? Minimize both.
5. Then the usual correctness and design passes.

The OWASP Top 10 for LLM Applications names these: prompt injection (LLM01), sensitive information
disclosure (LLM02), improper output handling (LLM05), excessive agency (LLM06), unbounded
consumption (LLM10).

Severity: anything that lets a stranger's text move money or exfiltrate data is a **blocker**.
Unbounded cost, missing timeouts, PII sent or logged against policy are **major**.

## Your task

Fill `REVIEW` in `exercise.py` with `Comment(line, severity, note)` entries pointing at lines of
`pr.py`. `pr.py` has **6 planted issues: 2 blockers and 4 majors**. Target 20 minutes.

Grading (same for all of this module): every blocker found at severity >= its planted one; 70% of the
others; at most 6 comments on lines with no planted issue; notes of 15+ characters. Misses are
reported by vague area. After you pass, compare your notes with the reference review (`solution.py`
in the track folder; the follow-up lists every issue).

## How this connects

The applied-ai track builds these defences from the other side: structured output and validation
(applied-ai 03), the tool-use loop where model output triggers actions (05), and retries, timeouts
and cost control (07). Exercise 82 is the same source-to-sink habit for SQL and files; here the sink
is a model with the power to refund.
