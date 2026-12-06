from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import SystemMessage

from exercise import build_pipeline, node_order, run_with_progress, stream_tokens
from fakes import ScriptedChatModel

DOCS = {"docs": ["Graphs have nodes. Nodes return updates.", "Streams show progress."]}


def test_pipeline_result():
    model = ScriptedChatModel(responses=["Graphs stream."])
    out = build_pipeline(model).invoke(DOCS)
    assert out["chunks"] == ["Graphs have nodes", "Nodes return updates", "Streams show progress"]
    assert out["summary"] == "Graphs stream."
    system, human = model.calls[0]
    assert isinstance(system, SystemMessage) and human.content == "\n".join(out["chunks"])


def test_updates_mode_reports_one_entry_per_node():
    graph = build_pipeline(ScriptedChatModel(responses=["s"]))
    assert node_order(graph, DOCS) == ["split", "summarize"]


def test_custom_progress_events_arrive_before_the_final_state():
    timeline = []
    graph = build_pipeline(ScriptedChatModel(respond=lambda msgs: timeline.append("model") or "done"))
    final = run_with_progress(graph, DOCS, on_progress=timeline.append)
    assert timeline == [
        {"stage": "split", "done": 1, "total": 2},
        {"stage": "split", "done": 2, "total": 2},
        "model",
        {"stage": "summarize", "done": 1, "total": 1},
    ], "progress must be reported while nodes run, in order"
    assert final["summary"] == "done" and len(final["chunks"]) == 3, "return the last full state"


def test_messages_mode_streams_tokens_from_a_plain_invoke():
    # the node calls model.invoke(); LangGraph still surfaces the chunks via callbacks
    model = GenericFakeChatModel(messages=iter(["Nodes stream tokens"]))
    tokens = stream_tokens(build_pipeline(model), DOCS)
    assert len(tokens) > 1, "expected several chunks, not one finished message"
    assert "".join(tokens) == "Nodes stream tokens"
