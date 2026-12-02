# A single LLM node

**Why this exists.** So far nodes were pure Python. An LLM node is the same thing: a function that
reads state, calls a **chat model**, and returns an update. Nothing magic. Everything in the rest of
the track (tools, planners, critics, supervisors) is this node plus wiring.

**First principles**
- A LangChain chat model has `model.invoke(list_of_messages) -> AIMessage`. ChatAnthropic, OpenAI,
  local models and test fakes all share this interface.
- **Dependency injection**: the graph builder takes `model` as a parameter. Production passes
  `ChatAnthropic(...)`; tests pass a fake that returns scripted replies, offline and deterministic.
- The **system prompt** is configuration, not conversation. Build it into the call
  (`[SystemMessage(prompt), *state["messages"]]`) instead of storing it in state, so it never
  duplicates, and you can change it without migrating history.
- Read the reply's text with `msg.text`: `content` may be a string *or* a list of content blocks
  (Anthropic returns blocks), `.text` flattens both to a string.

```
START -> chatbot -> END
          |
          +-- model.invoke([System, ...history]) -> AIMessage (appended via add_messages)
```

**About `fakes.py`.** This folder ships `ScriptedChatModel`: give it `responses=[...]` (strings or
`AIMessage`s) or a `respond=lambda messages: ...` function; it records every call in `.calls`. It is
how all the tests in this track stay offline. Read it; it is 40 lines.

## Your task (`exercise.py`)
1. `build_chatbot(model, system_prompt)`: a `MessagesState` graph with one node named `"chatbot"`
   that calls `model.invoke([SystemMessage(system_prompt), *state["messages"]])` and appends the reply.
   Return the compiled graph.
2. `ask(graph, question) -> str`: invoke the graph with a single user message and return the text of
   the last message (use `.text`).
