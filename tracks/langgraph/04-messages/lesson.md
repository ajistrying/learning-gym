# Messages and add_messages

**Why this exists.** Chat models take a **list of messages** and return one more. So almost every
LLM graph keeps a `messages` key. Plain `operator.add` would only append; real agents also need to
*edit* history (redact secrets, rewrite a tool call) and *forget* it (trim old turns to save tokens).

**First principles**
- Messages are objects: `HumanMessage`, `AIMessage`, `SystemMessage`, `ToolMessage`. Each has
  `content` and an `id`.
- `add_messages` is the reducer for message lists. It:
  1. coerces shorthand (`("user", "hi")`, `"hi"`, dicts) into message objects,
  2. gives every message without an id a fresh uuid,
  3. **upserts by id**: unknown id -> append; known id -> replace in place,
  4. deletes the message for each `RemoveMessage(id=...)` in the update.
- `MessagesState` is a ready-made `TypedDict` with
  `messages: Annotated[list[AnyMessage], add_messages]`. Subclass it to add more keys.

```python
{"messages": [HumanMessage("[redacted]", id=old.id)]}  # replace
{"messages": [RemoveMessage(id=old.id)]}               # delete
{"messages": [AIMessage("hi")]}                        # append
```

The graph for this stage, still with no LLM:

```
START -> redact -> respond -> trim -> END
```

`redact` scrubs secrets *before* anything reads them, `respond` plays the role of the model,
`trim` keeps the conversation bounded.

## Your task (`exercise.py`)
Use `MessagesState` as the state.

1. `redact(state)`: for every `HumanMessage` whose content contains `"password"` (any case), return a
   replacement `HumanMessage("[redacted]", id=<same id>)`. Return `{"messages": []}` if nothing matches.
2. `respond(state)`: append `AIMessage(f"You said: {content}")` where `content` is the content of the
   **last** `HumanMessage` (after redaction).
3. `trim(state)`: keep only the last `KEEP` (4) messages by returning a `RemoveMessage` for each older
   one. Return `{"messages": []}` if there is nothing to trim.
4. `build_graph()`: the pipeline above, compiled.
