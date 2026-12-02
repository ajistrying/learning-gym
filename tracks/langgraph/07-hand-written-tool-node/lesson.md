# Write your own tool node

**Why this exists.** `ToolNode` and `tools_condition` are convenient, but they hide the contract
between the model and your code. You will need to customise it soon (approvals in stage 11, custom
error policies, permissions), so build it once by hand.

**The contract**
1. The last message is an `AIMessage`. Its `tool_calls` is a list of
   `{"name": str, "args": dict, "id": str}`.
2. For **every** call you must append exactly one
   `ToolMessage(content=str, tool_call_id=call["id"], name=call["name"])`. Providers reject a
   conversation where a tool call has no matching result.
3. Errors are **observations**, not crashes. A bad argument or an unknown tool becomes a ToolMessage
   with `status="error"` and a text like `"Error: ..."`, so the model can read it and try again.

```
             +-------------------------+
             v                         |
START -> agent --route--> tools (yours)
             |
             +-- END (no tool calls)
```

**What `ToolNode` adds on top** (good to know, not needed here): running calls concurrently,
injecting state/config into tools, returning `Command`s from tools, and configurable error handling.

**Routing.** `tools_condition` is just: "is the last message an AIMessage with non-empty
`tool_calls`?" Write that yourself too.

## Your task (`exercise.py`)
`build_agent` is done for you; it uses your two functions.

1. `make_tool_node(tools)` returns a node function `(state) -> {"messages": [ToolMessage, ...]}`:
   - look tools up by `tool.name`;
   - run each call with `tool.invoke(call["args"])`, content `str(result)`;
   - unknown tool -> content `"Error: unknown tool <name>"`, `status="error"`;
   - exception -> content `f"Error: {exc}"`, `status="error"`;
   - always set `tool_call_id` and `name`; keep the order of `tool_calls`.
2. `route(state) -> "tools" | END`: `"tools"` iff the last message is an `AIMessage` with tool calls.
