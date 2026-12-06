# Evals: a tiny offline harness for an agent

**The problem.** You changed the system prompt, swapped a model, or edited a tool description. Is the
agent better or worse? Without evals the honest answer is "it seemed fine on the three things I tried".
Agents make this harder than single LLM calls: the same right answer can come from a sensible path or
from a lucky one, and a wrong path (extra tool calls, loops) costs money even when the answer is right.
So you grade **outcome and trajectory**, on a fixed dataset, and compare versions automatically.

## The pieces

```
GOLDEN cases --> run_agent (black box: answer, trajectory, steps, error)
                    |--> check_answer      (deterministic: expected substring)
                    |--> check_trajectory  (deterministic: tools in order, step budget)
                    |--> judge             (LLM-as-judge: rubric -> structured Score)
                 --> evaluate: per-case results + aggregate metrics
baseline report + candidate report --> compare: pass-rate delta, regressed?, newly failing ids
```

## Grader options

| Grader | Use for | Strength | Weakness |
|---|---|---|---|
| Exact / substring / regex | Facts, numbers, formats | Free, deterministic, debuggable | Brittle to phrasing; can't judge quality |
| Trajectory: strict order | Workflows where order matters (look up, then act) | Catches wrong tools, loops, skipped steps | Penalises equally good alternative paths |
| Trajectory: unordered / subset | "Must call X at some point", "never call Y" | Tolerant of valid variation | Misses ordering bugs |
| Step / cost budget | Efficiency | Catches runaway loops early | Needs a sensible budget per case |
| LLM-as-judge with rubric | Tone, completeness, groundedness | Grades what code can't | Costs money, non-deterministic, biased (length, self-preference); must itself be validated against human labels |
| Human review | Ground truth, judge calibration | The real standard | Slow, expensive; sample it |

Use the cheapest grader that measures what you care about; reach for a judge only for qualities code
can't check, and give it a **rubric with discrete scores**, a reference answer, and structured output,
not "is this good?".

**Dataset design.** Small and sharp beats big and vague: each case is there because it represents real
traffic, a past bug, or an edge (no-tool question, arithmetic, a case that must not call a tool). Every
production incident becomes a case. Keep ids stable so you can diff versions case by case.

**Regression detection.** Aggregates hide swaps: v2 can fix one case and break another at the same
pass rate. Report both the pass-rate delta (with a tolerance, because judges and models are noisy)
**and** the ids that newly fail. CI fails when `regressed` is true; a human reads `newly_failing`.

**Harness robustness.** One case raising must not kill the run: catch it, record the error, count the
case as failed. Otherwise a crashing candidate produces no report, and "no report" is easy to ignore.

## When NOT to (over)do it
- Don't start with a 500-case dataset and a judge; start with 10-20 hand-written cases and code graders.
- Don't use an LLM judge for something a regex can check.
- Don't trust a judge you haven't compared against human labels on a sample.
- Don't gate deploys on a metric with more run-to-run noise than your tolerance (run several trials,
  or use pass@k / pass^k for non-deterministic agents).

## Failure modes
- Overfitting the prompt to the golden set: keep a held-out set, refresh with production samples.
- Trajectory checks so strict that every refactor "regresses".
- Judge drift: the judge model is upgraded and scores shift; pin its version, re-calibrate.
- Evaluating only final answers: a correct answer after 14 tool calls is a cost regression.

## What an interviewer would probe
1. How do you build the first dataset, and how does it grow after launch?
2. When do you grade the trajectory instead of just the answer? Strict or flexible matching?
3. How do you know your LLM judge is right? What biases does it have?
4. Agents are non-deterministic: how do you tell a real regression from noise?
5. How do offline evals relate to online monitoring of production traffic?

## Your task (`exercise.py`)
`Case`, `GOLDEN`, `RUBRIC` and `Score` are given. `agent.py` holds the agent under test (stage 06).
1. `run_agent(graph, question)`: invoke with `{"messages": [HumanMessage(question)]}`; return
   `{"answer": last AIMessage text, "trajectory": tool names from every AIMessage's tool_calls in order,
   "steps": number of AIMessages, "error": None}`. On any exception return
   `{"answer": "", "trajectory": [], "steps": 0, "error": repr(e)}`.
2. `check_answer(case, run)`: `case.expected` in the answer, case-insensitive.
3. `check_trajectory(case, run)`: trajectory **equals** `case.tools` and `steps <= case.max_steps`.
4. `judge(judge_model, case, run)`: `judge_model.with_structured_output(Score)` invoked with
   `[SystemMessage(RUBRIC), HumanMessage(...)]` where the human message contains
   `f"Question: {case.input}\nReference: {case.expected}\nAnswer: {run['answer']}"`.
5. `evaluate(graph, cases, judge_model, judge_threshold=4)` -> `{"results": [...], "metrics": {...}}`.
   Each result: `{"id", "run", "answer_ok", "trajectory_ok", "judge": score.model_dump(), "passed"}`,
   where `passed` needs both checks and `min(correctness, groundedness) >= judge_threshold`.
   Metrics: `n`, `pass_rate`, `answer_accuracy`, `trajectory_accuracy`, `mean_correctness`. Results keep
   dataset order.
6. `compare(baseline, candidate, tolerance=0.05)` -> `{"pass_rate_delta": cand - base,
   "regressed": delta < -tolerance, "newly_failing": ids passed in baseline, failed in candidate}`.

## How this connects
Every earlier design stage made a claim ("the policy blocks injection", "degraded answers are
labelled", "context trimming doesn't lose facts"); evals are how you check those claims stay true.
Stage 30 adds the online half: the per-run telemetry that production evals and dashboards are built on.
