import json
from pathlib import Path

import pytest

from exercise import (JUDGE_SCHEMA, JUDGE_SYSTEM, bucket, deterministic_checks, evaluate, gate, judge_request,
                      parse_verdict, recall_at_k, reciprocal_rank)
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client, load
from retrieval import load_docs

HERE = Path(__file__).parent
DOCS = {d["id"]: d for d in load_docs()}
CASES = json.loads((HERE / "eval_set.json").read_text())
CASE = {c["id"]: c for c in CASES}
RUNS = {n: json.loads((HERE / f"runs_{n}.json").read_text())["runs"] for n in "ab"}
RUN = {n: {r["case_id"]: r for r in RUNS[n]} for n in "ab"}
live = pytest.mark.skipif(not LIVE, reason="set GYM_LIVE=1 to call the real API (costs money)")


def report(name):
    client = ReplayClient(*[f"judge_{name}_{c['id']}" for c in CASES])
    return evaluate(client, CASES, RUNS[name], DOCS), client


class TestRetrievalMetrics:
    def test_recall_is_the_share_of_gold_retrieved(self):
        assert recall_at_k(["kb-08", "kb-02"], ["kb-08", "kb-22", "kb-02"]) == 1.0
        assert recall_at_k(["kb-08", "kb-02"], ["kb-08"]) == 0.5
        assert recall_at_k(["kb-33"], ["kb-38"]) == 0.0

    def test_reciprocal_rank_of_the_first_gold_hit(self):
        assert reciprocal_rank(["kb-33"], ["kb-38", "kb-33", "kb-29"]) == 0.5
        assert reciprocal_rank(["kb-08", "kb-02"], ["kb-22", "kb-02"]) == 0.5
        assert reciprocal_rank(["kb-33"], ["kb-38"]) == 0.0

    def test_unanswerable_cases_have_no_retrieval_score(self):
        assert recall_at_k([], ["kb-18"]) is None and reciprocal_rank([], ["kb-18"]) is None


class TestDeterministicChecks:
    def test_good_run_passes_every_check(self):
        checks = deterministic_checks(CASE["failed-payment"], RUN["a"]["failed-payment"])
        assert checks == {"not_truncated": True, "citations_valid": True, "cites_when_answering": True,
                          "refusal_matches": True}

    def test_truncated_answer_with_a_broken_citation(self):
        checks = deterministic_checks(CASE["failed-payment"], RUN["b"]["failed-payment"])
        assert checks["not_truncated"] is False and checks["cites_when_answering"] is False

    def test_refusing_an_answerable_question(self):
        assert deterministic_checks(CASE["offline-mobile"], RUN["b"]["offline-mobile"])["refusal_matches"] is False

    def test_refusing_an_unanswerable_question_is_right(self):
        assert all(deterministic_checks(CASE["nonprofit-discount"], RUN["a"]["nonprofit-discount"]).values())

    def test_citing_a_document_that_was_not_retrieved(self):
        run = {**RUN["a"]["refund-monthly"], "answer": "Monthly plans are not refundable [kb-12]."}
        assert deterministic_checks(CASE["refund-monthly"], run)["citations_valid"] is False


class TestJudge:
    def test_judge_request_shape(self):
        req = judge_request(CASE["admin-invoices"], RUN["b"]["admin-invoices"], DOCS)
        assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] == 300
        assert req["system"] == JUDGE_SYSTEM
        assert req["output_config"] == {"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}}
        [msg] = req["messages"]
        assert msg["role"] == "user"
        assert msg["content"] == (
            "<question>Can an Admin download invoices?</question>\n<context>\n"
            f'<document id="kb-08">\n{DOCS["kb-08"]["text"]}\n</document>\n</context>\n'
            f"<reference>{CASE['admin-invoices']['reference']}</reference>\n"
            f"<answer>{RUN['b']['admin-invoices']['answer']}</answer>"
        )

    def test_parse_verdict(self):
        v = parse_verdict(load("judge_b_failed-payment"))
        assert v["faithful"] is True and v["correct"] is False and "read-only" in v["reasoning"]

    def test_judge_catches_a_planted_unfaithful_answer(self):
        # Calibration: a hand-planted answer ("boards are deleted after 30 days") the judge must reject.
        v = parse_verdict(load("judge_calibration_planted"))
        assert v["faithful"] is False and v["correct"] is False


class TestBucket:
    ok = {"not_truncated": True, "citations_valid": True, "cites_when_answering": True, "refusal_matches": True}

    def test_pass_needs_judge_and_checks(self):
        assert bucket(CASE["refund-monthly"], self.ok, {"faithful": True, "correct": True}, ["kb-11"]) == "pass"
        truncated = {**self.ok, "not_truncated": False}
        assert bucket(CASE["refund-monthly"], truncated, {"faithful": True, "correct": True}, ["kb-11"]) == "generation_error"

    def test_retrieval_miss_when_no_gold_was_retrieved(self):
        assert bucket(CASE["offline-mobile"], self.ok, {"faithful": True, "correct": False}, ["kb-38"]) == "retrieval_miss"

    def test_generation_error_when_gold_was_there(self):
        assert bucket(CASE["offline-mobile"], self.ok, {"faithful": False, "correct": True}, ["kb-33"]) == "generation_error"


class TestEvaluate:
    def test_baseline_config_a(self):
        rep, client = report("a")
        assert len(client.requests) == 5
        assert client.requests[1] == judge_request(CASE["offline-mobile"], RUN["a"]["offline-mobile"], DOCS)
        m = rep["metrics"]
        assert m["n"] == 5 and m["recall"] == 1.0 and m["mrr"] == pytest.approx(0.875)
        assert (m["faithfulness"], m["correctness"], m["checks_pass_rate"], m["pass_rate"]) == (1.0, 1.0, 1.0, 1.0)
        assert m["mean_tokens"] == pytest.approx(sum(r["input_tokens"] + r["output_tokens"] for r in RUNS["a"]) / 5)
        assert rep["buckets"] == {"pass": 5, "retrieval_miss": 0, "generation_error": 0}
        assert [r["id"] for r in rep["results"]] == [c["id"] for c in CASES]
        assert rep["results"][4]["recall"] is None

    def test_cheaper_config_b_error_analysis(self):
        rep, _ = report("b")
        m = rep["metrics"]
        assert m["recall"] == pytest.approx(0.625) and m["mrr"] == pytest.approx(0.75)
        assert m["faithfulness"] == 1.0 and m["correctness"] == pytest.approx(0.6) and m["pass_rate"] == pytest.approx(0.2)
        assert m["mean_tokens"] < report("a")[0]["metrics"]["mean_tokens"]
        assert {r["id"]: r["bucket"] for r in rep["results"]} == {
            "refund-monthly": "generation_error",   # judge says correct, but the answer was cut off
            "offline-mobile": "retrieval_miss",     # k=1 retrieved kb-38, so the model rightly refused
            "admin-invoices": "generation_error",
            "failed-payment": "generation_error",
            "nonprofit-discount": "pass",
        }
        assert rep["buckets"] == {"pass": 1, "retrieval_miss": 1, "generation_error": 3}


class TestGate:
    def test_cheaper_config_is_blocked(self):
        out = gate(report("a")[0], report("b")[0])
        assert out["deltas"]["recall"] == pytest.approx(-0.375) and out["deltas"]["faithfulness"] == 0.0
        assert out["regressed"] == ["recall", "correctness", "pass_rate"]
        assert out["newly_failing"] == ["refund-monthly", "offline-mobile", "admin-invoices", "failed-payment"]
        assert out["ship"] is False

    def test_same_config_ships(self):
        a = report("a")[0]
        assert gate(a, a) == {"deltas": {"recall": 0.0, "faithfulness": 0.0, "correctness": 0.0, "pass_rate": 0.0},
                              "regressed": [], "newly_failing": [], "ship": True}

    def test_tolerance_absorbs_small_drops(self):
        a = report("a")[0]
        b = {"metrics": {**a["metrics"], "correctness": 0.95}, "results": a["results"]}
        assert gate(a, b, tolerance=0.1)["ship"] is True
        assert gate(a, b)["regressed"] == ["correctness"]


@live
def test_live_judge_on_a_recorded_run():
    req = judge_request(CASE["failed-payment"], RUN["b"]["failed-payment"], DOCS)
    v = parse_verdict(live_client().messages.create(**{**req, "model": LIVE_MODEL}))
    assert v["faithful"] is True and isinstance(v["correct"], bool)
