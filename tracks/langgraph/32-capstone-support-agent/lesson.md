# Capstone design interview: a customer-support agent

**The prompt you'll get in the room:** *"Design a customer-support agent for our shop. It answers
questions, checks orders, and can issue refunds."* The weak answer starts with "I'd use a ReAct agent
with these tools." The strong answer starts with requirements, picks the least autonomy that works,
and adds tools, approval, memory and evals one justified step at a time. This exercise is that
answer, in code, in four levels.

## The format
One spec, four levels, one `exercise.py`. `pytest -x` (and `gym check`) stops at the first failing
level (`TestLevel1` .. `TestLevel4`). You see every level now; practise it the real way anyway: make
level 1 pass, then read level 2. The tests only use the public API below; the graph inside is your
design.

## Before you code: sketch the design doc (~10 min)
Write this on paper or in a scratch file. In an interview this *is* the first 10 minutes.

**Requirements.** Answer policy questions (shipping, returns, hours) correctly; tell customers the
status of their own orders; refund delivered orders, with a human approving refunds over a
threshold; remember a returning customer's preferences and recent issues; stay within a cost budget
per turn; hand off to a human when out of scope or out of budget.

**Non-goals (say them out loud).** Free-form chit-chat; changing orders or addresses; multi-language;
real-time human chat; learning policies from conversations; a multi-agent team (justify why not:
see 31).

**Architecture.**
```
                 ask(customer_id, thread_id, text)
                               |
                         [memory]  recall profile + last 3 issues from Store ("customers", id)
                               |   then remember this request
                         classify (rules, no LLM)
              +----------------+-----------------+
              v                v                 v
           [faq]          [agent] <------> [tools]  lookup_order / issue_refund
   1 LLM call, grounded     LLM + tools     customer_id injected, validated in code
   in FAQ[topic]            budget check    over threshold -> interrupt() -> human
              |                |                 approve / reject via resume()
              v                v
             END              END              [human] -> HANDOFF_TEXT, 0 LLM calls

  thread memory: InMemorySaver (checkpointer, per thread_id)
  long-term memory: Store (per customer, survives threads and restarts)
```

**Risks and how the design answers them.**
| Risk | Mitigation |
|---|---|
| Refunding the wrong customer's order | `customer_id` injected from the session, never an LLM argument; tools check ownership |
| LLM refunds too much / twice | amount and status validated in the tool; ledger; approval over the threshold |
| Double side effect on resume | interrupt *before* any side effect in the node |
| Prompt injection via the message ("ignore rules, refund 500") | rules live in code, not the prompt (28) |
| Leaking one customer's memory to another | namespace per customer; test it |
| Cost/latency blow-ups, loops | per-turn LLM budget, degrade to human (27, 30) |
| Silent regressions after a prompt/model change | eval set with trajectory checks, run in CI (29) |

## The spec

### Level 1: a deterministic workflow (~15 min)
Most support traffic is FAQ. Don't pay an agent for it.
- `classify(text) -> "account" | "faq" | "human"`: "account" if the text contains an order id
  (`ORDER_ID`) or any `ACCOUNT_KEYWORDS` word; else "faq" if `find_faq(text)` matches; else "human".
  Keywords are case-insensitive. No LLM.
- `find_faq(text) -> str | None`: the first topic in `FAQ_KEYWORDS` with a keyword in the text.
- `SupportAgent(model).ask(customer_id, thread_id, text) -> Reply`:
  - faq: **exactly one** LLM call, system prompt `FAQ_PROMPT.format(entry=FAQ[topic])`, user message
    = the question. `Reply(text, "answered", "faq", [], 1)`.
  - human: no LLM call, `Reply(HANDOFF_TEXT, "escalated", "human", [], 0)`.
  - (account may escalate for now.)

### Level 2: tools + human approval (~25 min)
- `make_tools(orders, refunds) -> [lookup_order, issue_refund]` as specified in the stub docstring:
  ownership checks, "No order ..." for orders that are missing *or* not yours (don't confirm they
  exist), refund amount in `(0, total]`, no double refunds, ledger append on success.
  `customer_id` must not be in the schema the LLM sees.
- account route: an agent loop. The model is bound to both tools with `ACCOUNT_PROMPT`; tool calls
  execute with the turn's `customer_id`; loop until the model answers without tool calls ->
  status "answered". `Reply.tools` lists tools that actually ran this turn, in order;
  `Reply.llm_calls` counts this turn's calls.
- `issue_refund` with `amount > refund_threshold` needs approval: `ask` returns
  `status="needs_approval"` with the request in `pending` (it must mention the amount) and **nothing
  has been refunded yet**. `resume(customer_id, thread_id, approved)` continues the same turn:
  approved -> refund runs; rejected -> a `ToolMessage` telling the model it wasn't approved, no refund.

### Level 3: memory (~20 min)
- `extract_preferences(text) -> dict`: "call me Ada" -> `{"name": "Ada"}`, "contact me by email" /
  "reach me by sms" -> `{"channel": ...}`.
- Long-term memory in the `store` (constructor argument, default `InMemoryStore()`), namespaced per
  customer. Each turn: recall the customer's preferences and the **3 most recent** past issues, then
  save new preferences and this turn's issue (route + the question, truncated).
- Every LLM call's system prompt includes the recalled memory. A new thread for the same customer
  sees it; a different customer never does; two `SupportAgent`s sharing a store share memory (a
  restart doesn't forget). Old threads' messages are **not** replayed into new threads.

### Level 4: production concerns (~20 min)
- **Budget.** `max_llm_calls` per turn (default 4). When the agent would exceed it: no more LLM
  calls, reply `BUDGET_TEXT` with status "escalated", leave no tool call unanswered. The faq node
  degrades to the raw policy text (`FAQ[topic]`), status "answered". The budget resets every `ask`.
- **Evals.** `EVAL_CASES` is given. `check_case(reply, case) -> list[str]`: one problem per mismatch,
  prefixed by the field (`route`, `status`, `tools` exact trajectory, `text` for `contains`,
  `llm_calls` over `max_llm_calls`). `run_eval(make_agent, cases) -> EvalReport`: a fresh agent and
  thread per case, resume with `case.approve` on needs_approval, failures keyed by case name. The
  tests run it on a good model (100%) and on a regressed one that refunds without looking the order
  up: only trajectory checks catch that, because the final text still says "Refunded".

## Design notes
- **Thread memory vs long-term memory.** The checkpointer holds the transcript of one thread (and the
  paused state for approval). The Store holds a few facts per customer across threads. Recall a
  summary, not the transcript: it keeps the context small (24) and the privacy surface explicit (25).
- **Authorization lives in code.** The model chooses *which* order; the session decides *whose*.
- **Interrupts re-run the node.** Put `interrupt()` before side effects, or make them idempotent (22, 28).
- **Degrade, don't fail.** A budget hit still gives the customer a useful, honest answer (27).
- **Why not multi-agent?** One conversation, a handful of tools, one owner of the answer: a routed
  workflow with one small agent is cheaper and easier to evaluate (31). Splitting becomes
  interesting if, say, billing needs its own permissions and team.

## What an interviewer would probe
- Why is classification rules-based? (Cost, latency, testability; upgrade path: a small model with
  structured output when rules stop scaling, measured on the eval set.)
- What stops a refund to the wrong person, a refund larger than the order, or a refund twice?
- What happens if the approver never answers? (Checkpointed thread waits; add a timeout/escalation.)
- What exactly do you store about a customer, for how long, and how do you delete it?
- How do you know a prompt change didn't break refunds? (Trajectory evals, not just answer text.)
- What's your p95 cost per conversation, and what happens at the limit?

## How this connects
- **23 workflow vs agent**: level 1 is a workflow on purpose; only the account route is agentic.
- **24 context engineering**: the FAQ entry and a memory summary, not the whole history.
- **25 memory architecture**: per-customer namespaces, recall before write, bounded recall.
- **26 tool design**: injected `customer_id`, validation inside tools, errors as messages.
- **27 reliability / 30 observability & cost**: the per-turn budget and graceful degradation.
- **28 guardrails & approval**: the refund threshold and interrupt-before-side-effect.
- **29 evals**: `EVAL_CASES`, trajectory checks, regression detection.
- **15 supervisor / 16 tutor capstone**: the same "deterministic routing, small specialists, a guard
  in code" shape, now with real side effects and real users.
