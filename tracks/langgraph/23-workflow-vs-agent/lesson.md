# Workflow vs agent: build the least agentic thing that works

**The problem.** A support inbox receives tickets: password resets, "where is my order", policy
questions, and the occasional angry customer threatening a chargeback. Someone proposes "an agent with
tools for everything." Most of these tickets have one correct answer and a regex finds it. Running a
ReAct loop on them adds latency, cost and new failure modes, and it buys nothing.

Anthropic's *Building effective agents* draws the line:
- **Workflows**: LLMs and tools orchestrated through **predefined code paths**. You decide the steps.
- **Agents**: the LLM **dynamically directs** its own process and tool use. The model decides the steps.

Its advice is to find the simplest solution and add complexity only when it clearly improves results.
The building block for both is the **augmented LLM**: one model call with retrieval, tools or memory
added. This exercise uses two workflow patterns:
- **Routing**: classify the input, then send it down a specialised path. The classifier can be code
  or an LLM.
- **Prompt chaining**: fixed steps, each feeding the next (here: retrieve policy, then generate). A
  programmatic gate between steps can stop the chain.

## Design options

| Design | LLM calls / ticket | Latency, cost | Predictable, testable | Handles the long tail | Use when |
|---|---|---|---|---|---|
| Rules only (if/regex) | 0 | lowest | fully | no | inputs are closed-form |
| **Rules + one augmented LLM call where needed** (this exercise) | 0-1 | low | mostly | yes, within the retrieved policy | most traffic is routine, some needs language |
| LLM router + specialised prompts | 1-2 | medium | routes are checkable with evals | yes | categories are fuzzy and rules miss too much |
| ReAct agent with tools | 2-N, unbounded | high, variable | hard: trajectories differ | yes, open-ended | you can't write the steps down in advance |

Read the table from the top: pick the first row that meets the quality bar, measured on real tickets.

```
              +-> escalate        (rules: legal/fraud terms, or nothing to ground an answer)
START -> triage -> password_reset  (canned reply)
              +-> order_status    (regex + lookup)
              +-> answer          (retrieve policy -> ONE LLM call)
```

**When NOT to do this.** If the task is open-ended (debug this repo, research this market), the steps
depend on what earlier steps find, so you can't write them as code. Use an agent there. The same goes
for a rule set that has grown to hundreds of brittle regexes: an LLM router that you evaluate is
probably cheaper to maintain.

**Failure modes to design for**
- *Rule precedence bugs*: "Refund A100 or I call my lawyer" matches both refunds and legal terms.
  Order your rules by risk: escalation wins.
- *Ungrounded generation*: if retrieval finds nothing, the model will still write a confident policy.
  Gate the LLM step on having context; escalate otherwise.
- *Silent drift*: rules don't adapt to new phrasings. Log each route and review the `escalate`
  bucket. That's where you learn which rules or FAQ entries are missing.
- *Agent creep*: each "just let the model decide" adds variance. Keep the LLM call budget a tested
  number, not an accident.

## What an interviewer would probe
1. "Why not just use an agent?" Talk about cost and latency per ticket, the variance in outputs and
   trajectories, how hard it is to test, and whether a worse trajectory could do damage.
2. "How do you know rules are good enough?" A labelled set of real tickets, route accuracy and
   escalation rate, and a promotion path from the `escalate` bucket to new rules or FAQ entries.
3. "Where would you put an LLM router, and how do you keep it safe?" A structured output over a
   closed set of routes, a confidence or `unknown` route, and a deterministic override for high-risk
   terms that always runs first.
4. "What's your LLM-call budget, and how do you enforce it?" Count calls per request in tests and in
   tracing, and alert on the p95.
5. "When would you move from this design to an agent?" When tickets need several dependent lookups
   that you can't write down in advance, and evals show the workflow failing on them.

## Your task (`exercise.py`)
Data and prompts are given (`ORDERS`, `FAQ`, `FAQ_KEYWORDS`, `ESCALATION_TERMS`, `ORDER_ID`, the reply
constants, `Ticket`).
1. `retrieve(text) -> list[str]`: the `FAQ` snippets whose `FAQ_KEYWORDS` (any of them) appear in
   the lower-cased text, in `FAQ` order.
2. `route_ticket(text) -> Route`, first match wins:
   any `ESCALATION_TERMS` -> `"escalate"`; `"password"` -> `"password_reset"`; an `ORDER_ID` match ->
   `"order_status"`; some `retrieve` hit -> `"answer"`; otherwise `"escalate"`.
3. `build_graph(model)` over `Ticket`: node `"triage"` sets `route`, then one node per route (named
   like the route) sets `reply` and goes to `END`:
   - `escalate` -> `ESCALATION_REPLY`; `password_reset` -> `PASSWORD_RESET_REPLY` (no model calls);
   - `order_status` -> `"Order A200 is processing."`, or for an unknown id a reply containing the id
     and `"couldn't find"` (no model calls);
   - `answer` -> exactly **one** `model.invoke([SystemMessage(ANSWER_PROMPT), HumanMessage(...)])`
     whose human message contains the retrieved policy and the ticket text, and nothing else from
     `FAQ`. No tools bound.

The tests count the fake model's calls: 7 tickets must cost exactly 2 LLM calls.

## How this connects
Stage 15's supervisor used an LLM to route between specialists. This stage asks whether you needed
one. The next stages (context, memory, tools) are the "augmentations" of the augmented LLM, and each
should earn its place the same way.
