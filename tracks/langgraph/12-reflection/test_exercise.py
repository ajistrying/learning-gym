from exercise import build_graph, make_router, make_writer, write
from fakes import ScriptedChatModel


def test_router():
    route = make_router(3)
    assert route({"critique": "  approved, nice", "iterations": 1}) == "end"
    assert route({"critique": "Too long.", "iterations": 1}) == "revise"
    assert route({"critique": "Too long.", "iterations": 3}) == "end"


def test_writer_includes_critique_on_revision():
    model = ScriptedChatModel(responses=["v2"])
    out = make_writer(model)({"task": "Summarise X", "draft": "v1", "critique": "Mention Y.", "iterations": 1})
    assert out == {"draft": "v2", "iterations": 2}
    prompt = model.calls[0][-1].content
    assert "Summarise X" in prompt and "v1" in prompt and "Mention Y." in prompt


def test_first_draft_has_no_critique_section():
    model = ScriptedChatModel(responses=["v1"])
    assert make_writer(model)({"task": "T"}) == {"draft": "v1", "iterations": 1}
    assert "Critique" not in model.calls[0][-1].content


def test_revises_until_approved():
    model = ScriptedChatModel(responses=["draft 1", "Missing the date.", "draft 2", "APPROVED"])
    out = build_graph(model).invoke({"task": "When was Python 3.12 released?"})
    assert out["draft"] == "draft 2" and out["iterations"] == 2 and len(model.calls) == 4


def test_stops_at_budget():
    model = ScriptedChatModel(respond=lambda msgs: "Still wrong." if "review" in msgs[0].content else "a draft")
    assert write(model, "T", max_iterations=2) == "a draft"
    assert len(model.calls) == 4  # writer, critic, writer, critic
