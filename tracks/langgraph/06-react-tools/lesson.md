# Tools and the ReAct loop

**Why this exists.** A model on its own can only produce text from what it already knows. To research,
it needs to **act**: search, compute, read files. Tool calling gives it a structured way to ask your
code to do something, and ReAct is the loop that lets it look at the result and decide again.

**First principles**
- `@tool` turns a typed, docstringed function into a tool: a name, a description and a JSON schema
  for its arguments. The model sees only that metadata.
- `model.bind_tools(tools)` returns a model that sends those schemas with each request.
- When the model wants a tool it returns an `AIMessage` whose `tool_calls` is a list of
  `{"name", "args", "id"}`. It does **not** run anything.
- Your graph executes the calls and appends one `ToolMessage(content=result, tool_call_id=id)` each.
  Then the model is called again and sees the results.
- Prebuilt helpers:
  - `ToolNode(tools)`: a node that runs every tool call in the last AIMessage.
  - `tools_condition`: a router returning `"tools"` if the last message has tool calls, else `END`.

```
             +--------------------+
             v                    |
START -> agent --tools_condition--+-> tools
             |
             +--(no tool calls)--> END
```

The loop ends when the model answers without calling a tool. (Stage 03's lesson applies: in a real
agent, keep `recursion_limit` sensible.)

`tools.py` gives you two offline tools: `search` over a tiny corpus and a `calculator`.

## Your task (`exercise.py`)
`build_agent(model, tools=TOOLS, system_prompt=SYSTEM_PROMPT)` returns a compiled `MessagesState`
graph:
1. Bind the tools to the model **once**, outside the node.
2. Node `"agent"`: call the bound model with `[SystemMessage(system_prompt), *messages]`, append reply.
3. Node `"tools"`: `ToolNode(tools)`.
4. Edges: `START -> agent`, conditional `agent -> tools_condition`, and `tools -> agent`.
