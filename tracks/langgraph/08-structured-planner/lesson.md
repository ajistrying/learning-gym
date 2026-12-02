# Structured output: a planner node

**Why this exists.** The ReAct agent decides one step at a time. For research questions it helps to
**plan first**: break the question into a few concrete steps, then execute them (next stage). A plan
is data your graph must loop over, so you want a `list[str]`, not a paragraph to parse.

**First principles**
- Describe the shape you want as a Pydantic model; the class docstring and field descriptions are
  sent to the model as instructions:

```python
class Plan(BaseModel):
    """A short, ordered research plan."""
    steps: list[str] = Field(description="Concrete research steps, in order")
```

- `model.with_structured_output(Plan)` returns a runnable whose `.invoke(messages)` returns a `Plan`
  instance. Under the hood (by default) it **binds `Plan` as a tool**, forces the model to call it,
  and validates the call's `args` with Pydantic. So structured output is tool calling you don't
  execute. Our `ScriptedChatModel` drives it by returning a tool call named `"Plan"`.
- Validate at the boundary. A schema guarantees *shape*, not *sense*: strip blanks, cap the length,
  and have a fallback so downstream nodes can rely on "plan is a non-empty list of at most N steps".

```
START -> planner -> END        state: {question, plan}
           |
           +-- model.with_structured_output(Plan).invoke([System, Human(question)])
```

## Your task (`exercise.py`)
1. Define `Plan` exactly as above (class name `Plan`, one field `steps: list[str]`).
2. `make_planner(model, max_steps=MAX_STEPS)` returns a node `(state) -> {"plan": [...]}` that:
   - calls `model.with_structured_output(Plan)` with
     `[SystemMessage(PLANNER_PROMPT), HumanMessage(state["question"])]`;
   - strips each step, drops empty ones, keeps at most `max_steps`;
   - if nothing is left, falls back to `[state["question"]]`.
   Create the structured runnable once, outside the inner function.
3. `build_graph(model)`: `START -> planner -> END` over `State`, compiled.
