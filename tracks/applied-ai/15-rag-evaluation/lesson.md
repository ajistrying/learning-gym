# RAG evaluation: which half failed?

**The problem.** A RAG answer can be wrong for two very different reasons: retrieval never surfaced the
right document, or it did and the model fumbled it (ignored it, cut off, invented a detail). The fixes live
in different places (index, chunking and k vs. prompt, model and max_tokens), so an eval that only says
"62% correct" doesn't tell you what to work on. You score the two halves separately, combine them into an
error bucket per case, and gate changes on that.

## The pieces

```
eval_set.json: question, gold_ids, reference answer      runs_a.json / runs_b.json: retrieved_ids, answer
        |                                                       |
        +--> retrieval metrics (ids only): recall@k, MRR        |
        +--> cheap checks (code): truncated? citations valid? refusal when (and only when) expected?
        +--> LLM judge (rubric + structured output): faithful? correct?
        --> bucket: pass | retrieval_miss | generation_error  --> metrics --> gate(baseline, candidate)
```

**Eval set.** Each case has the question, the **gold ids** (which documents contain the answer, so retrieval
can be scored without any model), and a human **reference answer** (so correctness can be judged).
Include unanswerable questions (no gold, reference = "should refuse"): they test the "I don't know"
behaviour from stage 13, and they're the cases a cost-cutting change quietly breaks.

**Retrieval metrics.** Recall@k = share of gold ids in the top k; MRR = 1/rank of the first gold hit.
Unanswerable cases have no retrieval score, so skip them in the mean instead of counting them as 0 or 1.

**Generation metrics.** *Faithfulness* (groundedness): is every claim supported by the retrieved context?
*Correctness*: does the answer agree with the reference? They are independent: "I don't know" is
perfectly faithful and wrong when the answer was retrievable; a correct fact from the model's memory is
correct and unfaithful (and will be wrong the day your docs change).

**Cheap checks before the judge.** Code catches truncation (`stop_reason == "max_tokens"`), invalid
citations and refusal mismatches for free, deterministically, on every case. The judge is for what code
can't see.

**The judge.** A rubric with binary verdicts and reasoning first, the reference and the context in the
prompt, and **structured outputs** (`output_config.format` with a JSON schema) so the verdict always
parses. Calibrate it: `judge_calibration_planted.json` is the judge's real verdict on an answer we planted
with a false claim ("boards are deleted after 30 days"). It must say unfaithful. In a real project you
label 50-100 cases by hand and measure agreement before trusting the judge.

**Error buckets.** pass if the judge and all checks agree; otherwise *retrieval_miss* when no gold doc was
retrieved, else *generation_error*. In the recorded data, config B's one retrieval miss (k=1 retrieved
kb-38, the model correctly refused) and three generation errors (all truncations) point at two fixes: raise
k, raise max_tokens.

**Regression gate.** Compare candidate to baseline per metric with a tolerance **and** list cases that newly
fail: an unchanged average can hide one fix and one break.

## Your task (`exercise.py`)
`JUDGE_SYSTEM`, `JUDGE_SCHEMA`, `citations_in`, `is_refusal` are given. Data: `eval_set.json`, `runs_a.json`
(BM25 k=3, max_tokens 400) and `runs_b.json` (k=1, max_tokens 40), both produced by stage 13's pipeline with
real Haiku calls; judge verdicts are recorded in `fixtures/`.
1. `recall_at_k`, `reciprocal_rank` (None for unanswerable cases).
2. `deterministic_checks(case, run)`.
3. `judge_request(case, run, docs_by_id)`, `parse_verdict(message)`.
4. `bucket(...)`, `evaluate(client, cases, runs, docs_by_id)`, `gate(baseline, candidate, tolerance)`.

## In production
- Grow the eval set from production: sample real questions weekly, label gold ids and references, and add
  every incident as a case. Keep ids stable so runs are comparable.
- Run retrieval metrics on every index change (they're free) and the judged eval on prompt/model changes.
- Pin the judge model and rubric version; re-calibrate against human labels when either changes.
- Online, you have no references: track the stage 13 validator issue rate, refusal rate, thumbs-down and
  "contact support" clicks, and route samples to human review.
- Non-determinism: run several trials per config before trusting a small delta; set the gate tolerance
  above the trial-to-trial noise.

## What an interviewer would probe
1. How do you build the first eval set for a RAG system with no users yet? How big?
2. Faithfulness vs correctness: give an answer that has one and not the other.
3. How do you know your LLM judge is right? What biases does it have?
4. Your recall@5 is 95% but users complain. What's your next measurement?
5. What goes in a CI gate for a RAG system, and what stays as a dashboard?

## How this connects
Applied-ai 10-12 introduced recall@k and MRR for a single retriever; here they become one column of a full
report. Stage 13's validator becomes the cheap-check layer, stage 14's before/after becomes a gated
comparison, and stage 16 runs this harness on the capstone assistant. LangGraph 29 (agent evals) is the
same harness for agents (golden set, judge, regression with newly failing ids); LangGraph 24's context
choices are exactly what a retrieval_miss bucket tells you to revisit.
