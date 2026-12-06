import asyncio

import pytest
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import NodeTimeoutError

from exercise import DEGRADED_NOTE, DEGRADED_PROMPT, TransientError, build_graph, is_transient, with_fallback
from fakes import ScriptedChatModel

QUESTION = {"request_id": "r1", "question": "When was Python 3.12 released?"}


class Search:
    """Async search tool. `script` items are raised if exceptions, returned otherwise; "hang" sleeps."""

    def __init__(self, *script):
        self.script, self.calls = list(script), 0

    async def __call__(self, query):
        self.calls += 1
        step = self.script.pop(0) if len(self.script) > 1 else self.script[0]
        if step == "hang":
            await asyncio.sleep(5)
        if isinstance(step, Exception):
            raise step
        return step


class Provider:
    """Delivery API that honours idempotency keys. `lose_ack_once`: commit, then crash before returning."""

    def __init__(self, lose_ack_once=False):
        self.delivered, self.keys, self.lose_ack_once = {}, [], lose_ack_once

    def send(self, text, idempotency_key):
        self.keys.append(idempotency_key)
        self.delivered.setdefault(idempotency_key, text)
        if self.lose_ack_once:
            self.lose_ack_once = False
            raise ProcessCrash("worker died after the provider committed")


class ProcessCrash(Exception):
    pass


def down(_messages):
    raise TransientError("529 overloaded")


def run(graph, inp, cfg=None):
    return asyncio.run(graph.ainvoke(inp, cfg))


def test_is_transient_classifies_errors():
    assert is_transient(TransientError("429"))
    assert is_transient(ConnectionError("reset"))
    assert is_transient(TimeoutError())
    assert is_transient(NodeTimeoutError("retrieve", 1.0, kind="run", run_timeout=1.0))
    assert not is_transient(ValueError("bad query"))
    assert not is_transient(PermissionError("403"))


def test_fallback_model_answers_when_primary_is_down():
    fallback = ScriptedChatModel(responses=["from fallback"])
    assert with_fallback(ScriptedChatModel(respond=down), fallback).invoke("hi").text == "from fallback"


def test_happy_path_uses_primary_and_docs():
    primary, fallback = ScriptedChatModel(responses=["October 2023."]), ScriptedChatModel(respond=down)
    search, provider = Search(["Python 3.12 was released in October 2023."]), Provider()
    out = run(build_graph(primary, fallback, search, provider), QUESTION)
    assert out["answer"] == "October 2023." and not out["degraded"]
    assert "October 2023" in primary.calls[0][-1].content, "the model must see the retrieved docs"
    assert fallback.calls == [] and provider.delivered == {"deliver:r1": "October 2023."}


def test_primary_down_falls_back_inside_the_graph():
    primary, fallback = ScriptedChatModel(respond=down), ScriptedChatModel(responses=["Fallback says 2023."])
    out = run(build_graph(primary, fallback, Search(["doc"]), Provider()), QUESTION)
    assert out["answer"] == "Fallback says 2023."
    assert len(primary.calls) == 1 and len(fallback.calls) == 1


def test_transient_tool_error_is_retried_then_succeeds():
    search = Search(TransientError("503"), ["Python 3.12 was released in October 2023."])
    out = run(build_graph(ScriptedChatModel(responses=["2023"]), ScriptedChatModel(), search, Provider()), QUESTION)
    assert search.calls == 2 and not out["degraded"] and out["docs"]


def test_permanent_tool_error_is_not_retried_and_degrades():
    primary = ScriptedChatModel(responses=["Probably 2023."])
    search = Search(ValueError("malformed query"))
    out = run(build_graph(primary, ScriptedChatModel(), search, Provider(), max_attempts=3), QUESTION)
    assert search.calls == 1, "a ValueError will fail the same way again: do not retry it"
    assert out["degraded"] and out["docs"] == []
    assert out["answer"] == DEGRADED_NOTE + "Probably 2023."
    system = primary.calls[0][0]
    assert isinstance(system, SystemMessage) and system.content == DEGRADED_PROMPT


def test_hanging_tool_times_out_retries_then_degrades():
    search = Search("hang")
    graph = build_graph(ScriptedChatModel(responses=["2023?"]), ScriptedChatModel(), search, Provider(),
                        tool_timeout=0.05, max_attempts=2)
    out = run(graph, QUESTION)
    assert search.calls == 2, "a timeout is transient: retried up to max_attempts"
    assert out["degraded"] and out["answer"].startswith(DEGRADED_NOTE)


def test_crash_mid_run_resumes_from_checkpoint_without_repeating_side_effects():
    primary, search, provider = ScriptedChatModel(responses=["October 2023."]), Search(["doc"]), Provider(lose_ack_once=True)
    graph = build_graph(primary, ScriptedChatModel(), search, provider, checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "t1"}}
    with pytest.raises(ProcessCrash):
        run(graph, QUESTION, cfg)
    assert graph.get_state(cfg).next == ("deliver",), "retrieve and answer are checkpointed; deliver is pending"

    out = run(graph, None, cfg)  # resume the same thread
    assert out["answer"] == "October 2023."
    assert search.calls == 1 and len(primary.calls) == 1, "completed nodes must not run again"
    assert provider.keys == ["deliver:r1", "deliver:r1"], "the retry must reuse the same idempotency key"
    assert provider.delivered == {"deliver:r1": "October 2023."}
