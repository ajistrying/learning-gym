# Your first Claude call, done right

**Why this exists.** Every applied-AI system starts with one HTTP call. Most production bugs in LLM code
are not prompt problems; they are "assumed the first block was text", "never checked why the model stopped",
"had no idea what a request cost". This exercise builds the thin wrapper you'll reuse for the rest of the track.

**First principles**
- **The Messages API is stateless.** Each request carries everything: `model`, `max_tokens` (a hard cap on
  output, a backstop, not a length instruction), an optional top-level `system` prompt, and `messages` (a list
  of `{"role": "user" | "assistant", "content": ...}`, starting with `user`).
- **The response is a list of typed content blocks**, not a string. You'll see `text`, `thinking` (current
  models think adaptively; Haiku 5.5 and Opus 5.5 do it by default, and the thinking text is empty unless
  you ask for summaries), `tool_use`, and more. Always filter by `block.type`.
- **`stop_reason` tells you whether the content is usable.** Read it *before* the content:

  | stop_reason | meaning | what to do |
  |---|---|---|
  | `end_turn` / `stop_sequence` | finished | use the text |
  | `max_tokens` | cut off mid-answer | treat as a failed attempt; raise the cap or shorten the task |
  | `refusal` | a safety classifier declined (HTTP 200!) | don't show partial output; `stop_details.category` says why |
  | `tool_use` | Claude wants you to run a tool | the agent loop (later exercises) |
  | `pause_turn` | a server-side tool loop paused | send the conversation back to continue |

- **`usage` is your bill.** `input_tokens` and `output_tokens` (thinking tokens are counted in output) times the
  per-million price. Cost visibility per call is how you catch a 10x regression before finance does.
- **Inject the client.** `ask(client, ...)` takes the client as an argument, so tests pass a `ReplayClient`
  that returns real recorded responses (`fixtures/*.json`) and production passes `anthropic.Anthropic()`.

**About `replay.py`** (read-only). `ReplayClient("capital")` returns the response in `fixtures/capital.json`
and records each request you made in `client.requests`, so the tests grade the exact request you built.
`GYM_LIVE=1 uv run pytest` also runs the `live` tests against the real API (costs fractions of a cent).

## Your task (`exercise.py`)
1. `text_of(message) -> str`: concatenate the text of all `text` blocks, skip everything else.
2. `cost_usd(model, usage) -> float`: dollars from `PRICES` (USD per million tokens, `(input, output)`).
   Unknown model raises `KeyError`.
3. `ask(client, question, *, system=None, model=DEFAULT_MODEL, max_tokens=1024) -> Reply`:
   - send one user turn; include `system` only when given (don't send `system=None`);
   - `refusal` raises `Refused(category)` (category from `stop_details`, `None` if absent);
     `max_tokens` raises `Truncated(partial_text)`; any other non-finished reason raises `UnexpectedStop(reason)`;
   - otherwise return `Reply(text, stop_reason, input_tokens, output_tokens, cost_usd)`.

## In production
- **Retries:** the SDK already retries 408/409/429/5xx and connection errors (default 2, exponential backoff).
  Don't wrap it in your own retry loop unless you need different behaviour; set `max_retries` / `timeout` on
  the client instead. Log `msg._request_id` on failures.
- **Latency:** time-to-first-token grows with input size; total latency grows with output tokens. Use streaming
  for anything user-facing or long: the SDK raises `ValueError` for a non-streaming request whose
  `max_tokens` it estimates would run past ~10 minutes.
- **Cost:** cache hits and writes, batch (50% off), and long-context tiers change the price; pull prices from
  config, not code, and reconcile with the Usage & Cost API.
- **Refusals are not errors at the HTTP layer.** If you only check status codes you'll ship empty answers.

## What an interviewer would probe
- "Why not `msg.content[0].text`?" (thinking/tool_use blocks come first; an empty `content` on a refusal.)
- "What do you do on `max_tokens`?" (not retry at the same cap: it fails the same way. Raise the cap, split the
  task, or stream.)
- "How would you estimate monthly cost for a feature?" (tokens per call from `usage` x calls/day x price;
  measure on real traffic; output tokens cost 5x input.)
- "Where does the API key live?" (env var / secret manager, never in code; the client reads `ANTHROPIC_API_KEY`.)

## How this connects
- The LangGraph track's **05 A single LLM node** wraps exactly this call behind `ChatAnthropic.invoke`; here
  you see what that abstraction hides (blocks, stop reasons, usage).
- Next: **02** builds prompts that this `ask()` sends; **03** makes the output machine-readable; **04** turns one
  call into a conversation.
