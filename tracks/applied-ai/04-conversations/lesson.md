# Conversations and context limits

**Why this exists.** A chatbot looks stateful, but the Messages API is not: every request resends the whole
conversation. That makes history *your* data structure, with your bugs: unbounded growth, cost that rises
every turn, context-window overflows, and half-written turns after an error.

**First principles**
- **Client-held history.** `messages` alternates `user` / `assistant`, starting with `user`. Turn N sends
  turns 1..N, so input tokens (and cost) grow with every turn. In the recording, turn 2 costs 86 input tokens
  versus 33 for turn 1.
- **Count, don't guess.** `client.messages.count_tokens(model=..., system=..., messages=...)` returns the exact
  `input_tokens` the real call would bill (the fixtures show `count2 == turn2.usage.input_tokens == 86`).
  It's free but rate-limited, and model-specific: never use another vendor's tokenizer (tiktoken undercounts
  Claude by 15-20%+).
- **A trimming policy is a product decision.** The simplest correct one: drop the oldest *pair* (user +
  assistant) until the history fits a budget, always keeping the newest user message. Budget = context window
  minus `max_tokens` minus a margin, or far less: cost and latency, not the 1M window, are usually the limit.
- **Keep assistant turns as text here.** If you store full content blocks, thinking blocks are bound to the
  history that produced them: deleting earlier turns invalidates them (a 400 on accounts where the
  history-editing check is enforced). Storing plain text sidesteps that; agents that must keep blocks use
  server-side compaction instead of trimming.
- **Turns are transactions.** If the call raises or stops for a bad reason, remove the user turn you appended,
  or the next `send` produces two user turns in a row and a confused model.

## Your task (`exercise.py`)
`Conversation(client, *, system=None, model=DEFAULT_MODEL, max_tokens=1024, max_input_tokens=100_000)` with
`self.messages: list[dict]`:
1. `count_tokens() -> int`: `client.messages.count_tokens` with `model`, `messages=self.messages`, and
   `system` only if set; return `.input_tokens`.
2. `trim()`: while `count_tokens() > max_input_tokens`, delete the two oldest messages; if only one message
   remains and it still doesn't fit, raise `ContextTooLong`.
3. `send(text) -> str`: append the user turn, `trim()`, call `messages.create` with `model`, `max_tokens`,
   `messages` (+ `system` if set). Require `stop_reason == "end_turn"`. On success append
   `{"role": "assistant", "content": reply_text}` and return the text; on any failure restore the history to
   what it was before `send` and re-raise (trimmed pairs may stay dropped).

In the tests, `count_tokens` is the real recorded response for the two-turn run, and a fake (1 token per
character) for the trimming cases so you can check the arithmetic by hand.

## In production
- **Cost/latency:** input grows ~linearly per turn, so total conversation cost grows quadratically. Prompt
  caching (a later exercise) makes the stable prefix ~10x cheaper; trimming bounds the rest.
- **Counting cost:** one `count_tokens` per loop iteration is fine for a demo; in production, count once,
  then subtract per-message counts you cached, or trim using the previous response's `usage.input_tokens`.
- **Failure modes:** context overflow (HTTP 400 or `stop_reason: "model_context_window_exceeded"`), lost
  facts after trimming, concurrent sends on one conversation (lock or queue per conversation), and history
  stored per user (persist it; it's user data with retention rules).
- **Alternatives:** summarise-then-trim, server-side compaction (beta), retrieval over old turns, and the
  API's server-managed message threads.

## What an interviewer would probe
- "Why does the 50th message cost more than the 1st?" (statelessness: the whole history is resent.)
- "How do you pick the token budget?" (window minus output minus thinking headroom; then cost/latency SLOs.)
- "What do you lose by trimming, and how do you mitigate it?" (early facts; summaries, pinned memory,
  retrieval, evals that ask about early turns.)
- "What happens if the API call fails mid-turn?" (roll back the user turn; idempotent retry from a valid state.)

## How this connects
- **01**'s `ask()` is one turn of this; **02**'s system prompt stays outside `messages` and is counted too.
- In the LangGraph track, **04 messages** (`MessagesState` + `add_messages`) is this history list, **10
  checkpointing** persists it per thread, and **24 context engineering** applies the trimming/summarising
  policies you wrote by hand here.
