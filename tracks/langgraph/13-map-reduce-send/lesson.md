# Map-reduce with Send

**Why this exists.** A research question often splits into independent sub-topics. Researching them
one after another (stage 09) is slow, and the number of sub-topics is only known at runtime. You want
**map**: one parallel worker per sub-topic, then **reduce**: combine the results.

**First principles**
- Static edges (stage 02's fan-out) fix the branches when you build the graph and give every branch
  the same state.
- `Send(node, payload)` is a *dynamic* edge. A routing function can return a **list** of them: one
  task per `Send`, all in the same super-step, each receiving **its own payload** as input instead of
  the graph state.
- The worker node can have its own input type (`TopicState`); it returns an update to the **parent**
  state. A reducer (`operator.add`) on `notes` is the fan-in: all workers' notes are merged.
- An edge `research -> write_report` runs the reducer node once, after all workers finished.

```
                      +-> research(topic 1) -+
START -> split --map--+-> research(topic 2) -+--> write_report -> END
                      +-> research(topic 3) -+
```

Workers run in parallel, so the order the model is called in is not fixed. Don't depend on it.

## Your task (`exercise.py`)
`Topics` (the structured-output schema) and the `split` node are given.

1. `fan_out(state) -> list[Send]`: one `Send("research", {"question": ..., "topic": t})` per subtopic.
2. `make_researcher(model)`: node taking a `TopicState`, calling
   `model.invoke([SystemMessage(RESEARCH_PROMPT), HumanMessage(...)])` with the question and topic,
   returning `{"notes": [f"## {topic}\n{reply.text}"]}`.
3. `make_reporter(model)`: one call with `SystemMessage(REPORT_PROMPT)` and all notes joined by blank
   lines (sorted, so the prompt is deterministic); returns `{"report": reply.text}`.
4. `build_graph(model)`: `START -> split`, conditional `split -> fan_out` (path map `["research"]`),
   `research -> write_report -> END`. Compiled.
