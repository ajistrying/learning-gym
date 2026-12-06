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
    raise NotImplementedError


def reciprocal_rank(gold: list[str], retrieved: list[str]) -> float | None:
    """1/rank of the first retrieved id that is gold, 0.0 if none; None when there is no gold."""
    raise NotImplementedError


# ---------- your task: cheap deterministic checks ----------

def deterministic_checks(case: dict, run: dict) -> dict:
    """{"not_truncated", "citations_valid" (every cited id was retrieved), "cites_when_answering" (refused or
    cites something), "refusal_matches" (refused exactly when the case has no gold ids)} -> bools."""
    raise NotImplementedError


# ---------- your task: LLM judge ----------

def judge_request(case: dict, run: dict, docs_by_id: dict, *, model: str = MODEL, max_tokens: int = 300) -> dict:
    """system=JUDGE_SYSTEM, thinking disabled, output_config json_schema JUDGE_SCHEMA, one user message with
    <question>, <context> (a <document id="..."> per retrieved id), <reference>, <answer> (format in the tests)."""
    raise NotImplementedError


def parse_verdict(message) -> dict:
    """The text of a structured-output response is JSON matching JUDGE_SCHEMA."""
    raise NotImplementedError


# ---------- your task: harness, error analysis, gate ----------

def bucket(case: dict, checks: dict, verdict: dict, retrieved: list[str]) -> str:
    """"pass" (judge faithful and correct, every check true), else "retrieval_miss" (the case has gold and none
    was retrieved), else "generation_error"."""
    raise NotImplementedError


def evaluate(client, cases: list[dict], runs: list[dict], docs_by_id: dict) -> dict:
    """One judge call per case, in case order. Returns {"results": [{"id", "recall", "rr", "checks", "verdict",
    "bucket"}], "metrics": {"n", "recall", "mrr", "faithfulness", "correctness", "checks_pass_rate", "pass_rate",
    "mean_tokens"}, "buckets": {"pass", "retrieval_miss", "generation_error"} counts}.
    Means skip None values (unanswerable cases have no recall)."""
    raise NotImplementedError


GATED = ("recall", "faithfulness", "correctness", "pass_rate")


def gate(baseline: dict, candidate: dict, tolerance: float = 0.0) -> dict:
    """{"deltas": candidate - baseline per GATED metric, "regressed": metrics with delta < -tolerance (GATED order),
    "newly_failing": ids that passed in baseline and not in candidate, "ship": nothing regressed or newly failing}."""
    raise NotImplementedError
