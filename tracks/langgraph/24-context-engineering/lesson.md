# Context engineering: a long conversation in a fixed budget

**The problem.** A support chat runs for an hour. Every turn appends messages, tool calls return
large results, and eventually the prompt hits the context window. Quality drops well before that:
Anthropic's *Effective context engineering* calls this **context rot**. The model's attention is a
finite budget, and every token you add competes with the ones that matter. Context engineering means
choosing the **smallest set of high-signal tokens** for each call, and choosing on purpose.

The agent's prompt has parts with different lifetimes:

| Part | Lifetime | How it's kept |
|---|---|---|
| System prompt | forever | rebuilt on every call, never trimmed |
| Pinned facts (customer, plan, ticket id) | forever, tiny | state field rendered into the system message |
| Running summary | grows slowly | rewritten by a summarizer when old turns are dropped |
| Recent turns | sliding window | kept **verbatim**, newest first, within `keep_tokens` |
| Dropped turns | gone from the prompt | folded into the summary, removed from state |

## Design options

| Strategy | Keeps detail | Extra LLM cost | Risk | Use when |
|---|---|---|---|---|
| Truncate (drop oldest) | recent only | none | forgets early facts (names, ids) | short tasks, stateless chit-chat |
| Sliding window + **pinned facts** | recent + what you pinned | none | you must know what to pin | known critical slots |
| **Window + running summary** (compaction) | gist of everything | one summarizer call per compaction | summary drift, lost detail | long sessions (this exercise) |
| Clear old tool results only | reasoning kept, bulky outputs gone | none | re-fetch if needed | tool-heavy agents |
| External notes / memory (stage 25) | anything, on demand | retrieval | recall quality | multi-session, very long horizons |

Real systems combine them. This exercise uses window + summary + pins with **hysteresis**:
compaction triggers when the full prompt exceeds `max_tokens`, and then cuts down to `keep_tokens`.
That way you pay for a summarizer call every few turns, not on every turn. The gap
`max_tokens - keep_tokens` must also cover the system prompt, the summary and the next turn.

**The invariant people miss.** An `AIMessage` with `tool_calls` and its `ToolMessage`s are one unit.
A window that starts on a `ToolMessage` whose call was dropped is an invalid request for most
providers. With Claude it's an API error, because every `tool_result` must answer a `tool_use` in the
previous turn. `trim_messages(..., start_on=("human", "ai"))` drops leading orphans. You can also
write the walk by hand.

```
[sys+pins+summary] | dropped: h0 ai(tool_call) tool h1 ai ... | kept: h5 ai h6 ai(tool_call) tool ai h7
                         \_ summarizer(old summary + dropped) -> new summary
                         \_ RemoveMessage(id) for each dropped message
```

**When NOT to compact.** Short tasks that fit easily; tasks where exact wording matters (legal
review, code diffs), where a summary throws away exactly what you need, so use retrieval or notes
instead; and providers where server-side context management or prompt caching already handle it.
Don't pay for a summarizer you don't need.

**Failure modes**
- *Summary drift*: each rewrite loses a little, and over many compactions details turn into "the
  customer had an issue". Mitigate by pinning critical facts, asking for ids and decisions
  explicitly, and keeping the summary length bounded.
- *Compaction thrash*: trigger == target means a summarizer call on every turn. Leave a gap.
- *One giant message*: a 50k-token tool result alone overflows any window. Cap tool output at the
  tool (stage 26).
- *Counting wrong*: approximate counters (chars/4) under-count code and non-English text. Leave a
  margin or use the provider's token counter.
- *Mid-loop compaction*: compaction can run between a tool result and the next model call. It must
  respect the tool-pair unit there too.

## What an interviewer would probe
1. "Why not just use a 1M-token context window?" Cost and latency scale with input size, attention
   degrades as context grows, and you still need a policy when even that fills up.
2. "What goes in the summary vs pinned vs retrieved?" Pin small, always-needed slots. Summarize the
   narrative. Retrieve large or rarely-needed detail.
3. "How do you test that compaction doesn't hurt quality?" Long scripted conversations with
   questions about early facts, comparing answers with and without compaction (stage 29).
4. "Where does compaction run, and who pays the latency?" In the hot path before the model call (as
   here), or in the background after the reply, so the next turn starts compacted.
5. "What breaks if you trim in the middle of a tool exchange?" Orphaned tool results or calls, which
   the API rejects, or a model that re-runs a side-effecting tool because it can't see the result.

## Your task (`exercise.py`)
Given: `SYSTEM_PROMPT`, `SUMMARY_PROMPT`, the `lookup_order` tool (`TOOLS`), `State` (`messages`,
`summary: str`, `pinned: list[str]`) and `count(messages)` (approximate tokens).
1. `system_message(summary, pinned) -> SystemMessage`: exactly `SYSTEM_PROMPT` when both are empty;
   otherwise starts with `SYSTEM_PROMPT` and contains every pinned fact and the summary.
2. `split_window(messages, keep_tokens) -> (dropped, kept)`: `kept` is the longest suffix with
   `count(kept) <= keep_tokens` that does not start with a `ToolMessage`; `dropped + kept == messages`.
3. `build_graph(model, summarizer, max_tokens=300, keep_tokens=150, checkpointer=None)`:
   - bind `TOOLS` to `model` once; nodes `"compact"`, `"agent"`, `"tools"` (`ToolNode(TOOLS)`);
     edges `START -> compact -> agent`, `agent -> tools_condition`, `tools -> compact`;
   - `compact`: if `count([system_message(...), *messages]) <= max_tokens` return `{}`. Otherwise
     split with `keep_tokens`, call `summarizer.invoke([SystemMessage(SUMMARY_PROMPT),
     HumanMessage(...)])` where the human message contains the **current summary** and the dropped
     messages (`get_buffer_string`), and return the new `summary` plus a `RemoveMessage(id=m.id)` for
     each dropped message;
   - `agent`: call the bound model with `[system_message(summary, pinned), *messages]`;
   - compile with `checkpointer`.

Tests run a 14-turn conversation with tool calls and check every model call: within `max_tokens`,
one system message holding the pins, no orphaned tool call or result, the summary chained from the
previous one, and the latest turn kept verbatim.

## How this connects
Stage 04's `add_messages` reducer is what makes `RemoveMessage` work, and stage 10's checkpointer
holds the compacted state between turns. Stage 25 moves facts out of the thread into a store that
outlives it, and stage 26 caps tool output so one result can't blow the budget.
