import json
import re

MODEL = "claude-haiku-5-5"
CITATION = re.compile(r"\[([\w#-]+(?:\s*,\s*[\w#-]+)*)\]")
JUDGE_SYSTEM = (
    "You grade one answer from a help-center assistant. You get the question, the retrieved context the "
    "assistant was given, a reference answer written by a human, and the assistant's answer.\n"
    "faithful: true if every factual claim in the answer is supported by the context. A refusal "
    "('I don't know') is faithful. Do not use outside knowledge.\n"
    "correct: true if the answer gives the user the key facts of the reference answer without contradicting "
    "it. If the reference says the assistant should not know, only a refusal is correct. A cut-off answer is "
    "correct only if the key facts are already stated.\n"
    "Write the reasoning (one or two sentences) before the verdicts."
)
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": {"type": "string"},
        "faithful": {"type": "boolean"},
        "correct": {"type": "boolean"},
    },
    "required": ["reasoning", "faithful", "correct"],
    "additionalProperties": False,
}


# ---------- given ----------

def citations_in(text: str) -> list[str]:
    return list(dict.fromkeys(i for g in CITATION.findall(text) for i in re.split(r"\s*,\s*", g)))


def is_refusal(text: str) -> bool:
    return text.strip().replace("’", "'").lower().startswith("i don't know")


# ---------- your task: retrieval metrics ----------

def recall_at_k(gold: list[str], retrieved: list[str]) -> float | None:
    """Share of gold ids that were retrieved; None when the case has no gold (unanswerable)."""
    if not gold:
        return None
    return sum(g in retrieved for g in gold) / len(gold)


def reciprocal_rank(gold: list[str], retrieved: list[str]) -> float | None:
    if not gold:
        return None
    for rank, id_ in enumerate(retrieved, start=1):
        if id_ in gold:
            return 1 / rank
    return 0.0


# ---------- your task: cheap deterministic checks ----------

def deterministic_checks(case: dict, run: dict) -> dict:
    refused = is_refusal(run["answer"])
    cited = citations_in(run["answer"])
    return {
        "not_truncated": run["stop_reason"] != "max_tokens",
        "citations_valid": all(c in run["retrieved_ids"] for c in cited),
        "cites_when_answering": refused or bool(cited),
        "refusal_matches": refused == (not case["gold_ids"]),
    }


# ---------- your task: LLM judge ----------

def judge_request(case: dict, run: dict, docs_by_id: dict, *, model: str = MODEL, max_tokens: int = 300) -> dict:
    context = "\n".join(f'<document id="{i}">\n{docs_by_id[i]["text"]}\n</document>' for i in run["retrieved_ids"])
    content = (f"<question>{case['question']}</question>\n<context>\n{context}\n</context>\n"
               f"<reference>{case['reference']}</reference>\n<answer>{run['answer']}</answer>")
    return {
        "model": model,
        "max_tokens": max_tokens,
        "system": JUDGE_SYSTEM,
        "thinking": {"type": "disabled"},
        "output_config": {"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
        "messages": [{"role": "user", "content": content}],
    }


def parse_verdict(message) -> dict:
    text = "".join(b.text for b in message.content if b.type == "text")
    return json.loads(text)


# ---------- your task: harness, error analysis, gate ----------

def bucket(case: dict, checks: dict, verdict: dict, retrieved: list[str]) -> str:
    if verdict["faithful"] and verdict["correct"] and all(checks.values()):
        return "pass"
    if case["gold_ids"] and not any(g in retrieved for g in case["gold_ids"]):
        return "retrieval_miss"
    return "generation_error"


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else 0.0


def evaluate(client, cases: list[dict], runs: list[dict], docs_by_id: dict) -> dict:
    by_case = {r["case_id"]: r for r in runs}
    results = []
    for case in cases:
        run = by_case[case["id"]]
        checks = deterministic_checks(case, run)
        verdict = parse_verdict(client.messages.create(**judge_request(case, run, docs_by_id)))
        results.append({
            "id": case["id"],
            "recall": recall_at_k(case["gold_ids"], run["retrieved_ids"]),
            "rr": reciprocal_rank(case["gold_ids"], run["retrieved_ids"]),
            "checks": checks,
            "verdict": verdict,
            "bucket": bucket(case, checks, verdict, run["retrieved_ids"]),
        })
    buckets = {b: sum(r["bucket"] == b for r in results) for b in ("pass", "retrieval_miss", "generation_error")}
    metrics = {
        "n": len(results),
        "recall": _mean(r["recall"] for r in results),
        "mrr": _mean(r["rr"] for r in results),
        "faithfulness": _mean(r["verdict"]["faithful"] for r in results),
        "correctness": _mean(r["verdict"]["correct"] for r in results),
        "checks_pass_rate": _mean(all(r["checks"].values()) for r in results),
        "pass_rate": buckets["pass"] / len(results),
        "mean_tokens": _mean(by_case[c["id"]]["input_tokens"] + by_case[c["id"]]["output_tokens"] for c in cases),
    }
    return {"results": results, "metrics": metrics, "buckets": buckets}


GATED = ("recall", "faithfulness", "correctness", "pass_rate")


def gate(baseline: dict, candidate: dict, tolerance: float = 0.0) -> dict:
    deltas = {m: candidate["metrics"][m] - baseline["metrics"][m] for m in GATED}
    regressed = [m for m in GATED if deltas[m] < -tolerance]
    before = {r["id"]: r["bucket"] for r in baseline["results"]}
    newly_failing = [r["id"] for r in candidate["results"] if before.get(r["id"]) == "pass" and r["bucket"] != "pass"]
    return {"deltas": deltas, "regressed": regressed, "newly_failing": newly_failing,
            "ship": not regressed and not newly_failing}
