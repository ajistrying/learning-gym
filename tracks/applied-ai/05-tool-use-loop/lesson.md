# Tool use from scratch: the agentic loop by hand

**Why this exists.** Every agent framework (LangGraph's `ToolNode`, the SDK's beta tool runner, Claude Code
itself) wraps the same twenty lines: call the model, run the tools it asked for, send the results back, repeat.
When a customer's agent misbehaves in production, those twenty lines are where you debug. Write them once by hand.

**First principles**
- A **tool definition** is data the model reads: `name`, `description` (when and how to use it; the model's main
  signal) and `input_schema` (JSON Schema for the arguments). The model never sees your Python function.
- When Claude wants a tool, the response has `stop_reason == "tool_use"` and one or more `tool_use` blocks in
  `content`: `{"type": "tool_use", "id": "toolu_...", "name": ..., "input": {...}}`. Nothing has run yet.
- You run each call and answer with a **user** message whose content is a list of `tool_result` blocks:
  `{"type": "tool_result", "tool_use_id": <the id>, "content": "..."}`. The id is how Claude pairs results with
  calls. Every `tool_use` must get exactly one result in the very next user message, with the `tool_result`
  blocks first in its content (any text goes after them).
- The API is stateless. Before the results, append the assistant turn **exactly as returned**
  (`{"role": "assistant", "content": response.content}`). That keeps every block, including thinking blocks,
  which newer models need back unchanged.
- **Parallel calls:** one assistant turn can hold several `tool_use` blocks (the recorded fixture asks for Paris
  and Tokyo at once). Answer them all in ONE user message, not one message each.
- **Errors are observations.** If a tool fails, send `is_error: true` with a useful message ("Unknown city
  'Atlantis'. Known cities: ...") and let the model recover. Raising kills the whole run for one bad argument.
- **Stop condition:** loop while `stop_reason == "tool_use"`. Anything else (`end_turn`, `max_tokens`,
  `refusal`, ...) ends the loop; the caller decides what that means. Always cap iterations: a confused model
  can call tools forever, and each turn re-sends the whole growing conversation.

```
messages = [user question]
loop (max N):
    response = create(tools, messages)
    messages += assistant(response.content)
    if response.stop_reason != "tool_use": return text
    messages += user([tool_result(id, output | error) for each tool_use])
```

The fixtures are a real recorded conversation with `claude-haiku-5-5`: the first response asks for two
weather lookups in parallel, the second answers.

## Your task (`exercise.py`)
1. Add the `to_fahrenheit` tool definition to `TOOLS` (one required `number` argument, `celsius`).
2. `execute_tool_calls(content, handlers=HANDLERS) -> list[dict]`: one `tool_result` per `tool_use` block, same
   order, matching `tool_use_id`, `content` as a string. Unknown tool or handler exception:
   `is_error: True` with the error text. Skip non-`tool_use` blocks.
3. `run_agent(client, question, *, tools, handlers, model, max_tokens, max_iterations) -> AgentResult`: the loop
   above. `AgentResult(text, stop_reason, iterations, messages)` where `iterations` counts API calls and `text`
   joins the final response's text blocks. Raise `MaxIterationsExceeded` after `max_iterations` calls that all
   ended in `tool_use`.

Run with `GYM_LIVE=1` to also run the loop against the real API.

## In production
- **Validate inputs before acting.** Schema validation is not authorization: the model's arguments are
  untrusted output. Check paths, ids and amounts like you would a user's form input. `strict: true` on a tool
  guarantees the arguments match the schema (schemas must set `additionalProperties: false`).
- **Side effects need gates.** Read-only tools can run freely; refunds, emails and deletes go through approval,
  idempotency keys, or both. The loop is where that gate lives.
- **Run parallel calls concurrently** (thread pool / asyncio) when they are independent I/O. Keep the result
  order and ids intact.
- **Keep tool results small.** A 50 KB JSON dump costs tokens on every later turn. Return what the model needs.
- **Forcing a call:** `tool_choice` `{"type": "any"}` / `{"type": "tool", ...}` returns a 400 on the newest
  models (Opus 5.5, Sonnet 5.5). Steer with the prompt and the description instead, and check whether a
  `tool_use` came back.
- **`pause_turn`:** with server-side tools (web search, code execution) a long turn can pause; append the
  assistant content and call again. This exercise only has client tools.
- The SDK has a beta tool runner (`client.beta.messages.tool_runner`) that runs this loop for you. Use it once
  you know what it does; drop to the manual loop when you need custom gating, transport or logging.

## What an interviewer would probe
- "What happens if you send the tool results without the preceding assistant message?" (400: a `tool_result`
  must answer a `tool_use` in the previous turn.)
- "The model called three tools in one turn and one failed. What do you send back?" (Three results, one with
  `is_error`, in one user message.)
- "How do you stop a runaway agent?" (Iteration cap, token/cost budget, wall-clock timeout, detecting repeated
  identical calls.)
- "Where does prompt caching fit?" (Tools render first, then system, then messages: keep the tool list stable
  and sorted, or every request misses the cache.)
- "Why is the cost of an agent roughly quadratic in turns?" (Each turn re-sends the whole history.)

## How this connects
- **langgraph 06 (ReAct tools)** and **07 (hand-written tool node)** are this loop inside a graph:
  `tools_condition` is your `stop_reason == "tool_use"` check, `ToolNode` is `execute_tool_calls`, and
  `ToolMessage.tool_call_id` is `tool_use_id`. `recursion_limit` is your `max_iterations`.
- **langgraph 21 / 27** add retries and fallbacks around nodes; exercise 07 here does the same directly on the
  API call.
- **langgraph 30** counts tokens per node; the `usage` on each response in this loop is the raw material.
- Next: **06 streaming** (show progress while the loop runs) and **07 reliability & cost**.
