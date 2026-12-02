# Planner-executor

**Why this exists.** ReAct is flexible but opaque: you don't know up front how many calls it will
make or what it is trying to do. **Plan-and-execute** separates thinking from doing: one call writes
a plan (stage 08), then a loop executes the steps one by one, each seeing the findings so far, and a
final call writes the answer. You get a visible, bounded process you can report, approve and resume.

**First principles**
- The loop's progress is **state**, not a variable: `past_steps` (a list with an `operator.add`
  reducer) holds `(step, result)` pairs, so `len(past_steps)` is the index of the next step.
- The router compares progress with the plan: more steps -> `"executor"`, else -> `"synthesize"`.
- Each executor call gets just what it needs: the question, the findings so far and the current
  step. Small focused prompts beat one giant transcript.

```
START -> planner -> executor --route--> synthesize -> END
                      ^   |
                      +---+ (more steps)
```

`make_planner` from stage 08 is already in the stub.

## Your task (`exercise.py`)
State: `question`, `plan`, `past_steps: list[tuple[str, str]]` (concatenating), `answer`.

1. `make_executor(model)` returns a node that:
   - picks `step = plan[len(past_steps)]`;
   - calls `model.invoke([SystemMessage(EXECUTOR_PROMPT), HumanMessage(prompt)])` where `prompt`
     contains the question, every previous `step: result` line, and the current step
     (use `format_findings` for the previous ones);
   - returns `{"past_steps": [(step, reply.text)]}`.
2. `route(state) -> "executor" | "synthesize"`.
3. `make_synthesizer(model)`: one call with `SystemMessage(SYNTH_PROMPT)` and a HumanMessage containing
   the question and all findings; returns `{"answer": reply.text}`.
4. `build_graph(model)`: the graph above, compiled. Node names: `planner`, `executor`, `synthesize`.
