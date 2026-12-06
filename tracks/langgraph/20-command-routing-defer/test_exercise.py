import pytest
from langgraph.types import Command

from exercise import build_audit, build_triage, triage


@pytest.mark.parametrize("text, target", [
    ("Please refund my last invoice", "billing"),
    ("App shows an ERROR on login", "tech"),
    ("Can I talk to someone?", "human"),
])
def test_triage_returns_a_command(text, target):
    cmd = triage({"text": text})
    assert isinstance(cmd, Command)
    assert cmd.goto == target and cmd.update == {"category": target}


def test_triage_graph_routes_without_conditional_edges():
    graph = build_triage()
    assert graph.invoke({"text": "crash on startup"}) == {
        "text": "crash on startup", "category": "tech", "handled_by": "tech"}
    assert graph.invoke({"text": "double charge"})["handled_by"] == "billing"
    assert graph.invoke({"text": "hello"})["handled_by"] == "human"


def test_triage_graph_draws_its_real_routes():
    edges = {(e.source, e.target) for e in build_triage().get_graph().edges}
    assert {("triage", "billing"), ("triage", "tech"), ("triage", "human")} <= edges
    assert ("triage", "__end__") not in edges, "declare where triage can go, or the diagram lies"


def test_deferred_join_runs_once_after_the_longer_branch():
    steps = list(build_audit().stream({}, stream_mode="updates"))
    ran = [name for step in steps for name in step]
    assert ran.count("report") == 1, f"report must run exactly once, ran: {ran}"
    assert ran[-1] == "report"
    final = build_audit().invoke({})
    assert final["report"] == ("3 findings: deps: outdated requests; licenses: GPL in vendor/; "
                               "lint: unused import")
