# Tool design: the contract between your system and the model

**The problem.** Agents fail at the tool boundary more than anywhere else. The model calls
`search_orders(limit=500)` and gets 80k tokens back. A refund times out, the model retries, and the
customer gets refunded twice. A Python traceback lands in the context and the model gives up. A
read-only agent, nudged by a prompt injection in an email, calls `refund_order`. None of these are
LLM problems. They're **API design** problems, and the API's consumer happens to be a model.

Anthropic's *Writing effective tools for agents* puts it this way: tools are a contract between
deterministic systems and non-deterministic agents. Design them for the agent's ergonomics (clear
names, few high-signal tools, token-efficient responses, actionable errors), then evaluate them.

## Design decisions

| Concern | Weak design | Better design (this exercise) | Why |
|---|---|---|---|
| Schema | `query: str`, undocumented args | typed args, `Field(description=..., ge/le/min_length)` | the schema is the only docs the model reads; constraints are enforced, not hoped for |
| Errors | raise -> traceback, or a bare `"Error"` string | `{"ok": false, "error": {code, message, retryable}}` as the **observation** | the model can branch on `code`, retry only when `retryable`, and the message says how to recover |
| Validation | inside business logic, if at all | at the boundary: pydantic rejects bad args -> `INVALID_ARGUMENT` naming the field | bad input never reaches the backend |
| Side effects | `refund(order, amount)` | required `idempotency_key`; same key -> same result; same key + different args -> `IDEMPOTENCY_CONFLICT` | retries (by the model, by your retry policy, after a crash) are safe |
| Output size | return everything | pagination (`cursor`, `limit <= 20`, `next_cursor`), summaries in lists, truncated big fields | protects the context budget (stage 24) |
| Permissions | every agent gets every tool | per-role allowlist: only those tools are bound **and** executable | a confused or injected model can't call what it doesn't have |

Two separate permission checks matter. Binding only the allowed tools stops the model *seeing* the
others. Checking again in the executor stops a model that *names* a tool anyway (hallucinated, or
injected via a document), and that check is the one enforcing security. The first only reduces
confusion.

```
model -> AIMessage.tool_calls -> run_tool_call:
            name not in allowlist?  -> PERMISSION_DENIED
            args fail the schema?   -> INVALID_ARGUMENT (which field, why)
            backend down?           -> UNAVAILABLE (retryable)
            tool's own checks       -> NOT_FOUND / INVALID_ARGUMENT / IDEMPOTENCY_CONFLICT
            else                    -> {"ok": true, "data": ...}
        -> ToolMessage(status="error"|"success") -> back to the model, the loop continues
```

**When NOT to go this far.** A one-off script with one read-only tool doesn't need idempotency keys
or roles. Don't wrap an existing well-designed API in a thinner one. And don't expose a 1:1 mirror of
your REST API: consolidate into the few task-shaped tools the agent actually needs.

**Failure modes**
- *Swallowing everything*: catching all exceptions as observations hides real bugs. Map the expected
  failures (validation, not found, outage) and let programming errors surface in your tracing.
- *Idempotency keys the model invents per call*: if the model makes up a new key on every retry,
  idempotency does nothing. Derive keys from the decision (ticket id + action), or have the
  orchestrator inject them.
- *Retry storms*: `retryable: true` without a retry budget and backoff (stage 27).
- *Leaky errors*: stack traces, SQL or internal hostnames in messages, which waste tokens and expose
  your internals.
- *Ambiguous names*: `search` vs `find` vs `lookup` across tools. Namespace and describe them.

## What an interviewer would probe
1. "Should tool errors be exceptions or return values?" Expected failures are observations the
   model can act on. Unexpected ones are bugs: log them, and return a generic retryable or
   non-retryable error.
2. "How do you make a side-effecting tool safe to retry?" Idempotency keys stored with the result,
   a conflict on mismatched args, the key derived from the business decision, and the same key reused
   across crash recovery (pairs with stage 11's interrupts).
3. "How do you stop an agent doing something it shouldn't?" Least-privilege tool sets per agent or
   role, executor-side checks, approvals for high-risk actions (stage 28), and never letting tool
   arguments choose the tenant.
4. "A tool returns too much data. What are your options?" Pagination, filters, summaries plus a
   detail tool, truncation with a flag, and a `response_format` (concise/detailed) parameter.
5. "How would you know your tool descriptions are good?" Evals on realistic tasks, reading
   transcripts for wrong-tool and wrong-argument calls, and measuring calls per task and error rates.

## Your task (`exercise.py`)
Given: `Backend` (fake DB: `order()`, `orders_for()`, `refunded_cents()`, `refunds`, `down`), `ok(data)`
and `err(code, message, retryable=False)` envelopes, `MAX_PAGE`, `MAX_NOTE_CHARS`, `ROLES`, `SYSTEM_PROMPT`.
1. `make_tools(backend)` -> `[search_orders, get_order, refund_order]` (`@tool`, every argument
   described via `Annotated[..., Field(description=...)]`, every description at least 30 chars):
   - `search_orders(customer_id, cursor=0, limit=5)` with `limit` constrained to `1..MAX_PAGE`;
     returns `ok({"items": [{order_id, status, total_cents}], "next_cursor": int | None, "total": n})`,
     ordered by order id.
   - `get_order(order_id)`: `ok({..., "refunded_cents", "notes" (cut to MAX_NOTE_CHARS), "notes_truncated"})`;
     unknown id -> `NOT_FOUND` with a message that mentions `search_orders`.
   - `refund_order(order_id, amount_cents > 0, idempotency_key (min 8 chars))`, with "idempotency" in
     its description: a known key returns the stored record (or `IDEMPOTENCY_CONFLICT` if the order
     or amount differ); `NOT_FOUND`; an amount over what's still refundable -> `INVALID_ARGUMENT`
     whose message includes that remaining amount; otherwise store and return
     `{"refund_id": f"R{n}", "order_id", "amount_cents"}`.
2. `run_tool_call(tools_by_name, call) -> ToolMessage`: `PERMISSION_DENIED` for a name not in the
   dict; pydantic `ValidationError` -> `INVALID_ARGUMENT` naming the bad field(s); `ConnectionError`
   -> `UNAVAILABLE`, retryable. Set `status="error"` on error envelopes.
3. `build_agent(model, backend, role)`: only `ROLES[role]` tools, bound once; a ReAct loop (`agent`,
   a `tools` node that runs every call through `run_tool_call`, `tools_condition`).

## How this connects
Stage 07 wrote a tool node by hand; this one gives it a contract. Stage 24's budget is why outputs are
paginated and truncated. Stage 27 (reliability) consumes `retryable`, and stage 28 (guardrails) adds
human approval in front of the side-effecting tool you just made idempotent.
