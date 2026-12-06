from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from pytest import approx

from exercise import Budget, build_graph, cost_of, merge_usage, summarize_run
from fakes import ScriptedChatModel


class Clock:
    """Injected clock: fakes advance it, so latencies are exact."""

    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def usage(i, o):
    return {"input_tokens": i, "output_tokens": o, "total_tokens": i + o}


def setup(replies, clock, tool_seconds=0.5):
    """`replies`: list of (AIMessage-or-str, input_tokens, output_tokens), or a callable for an endless loop."""

    @tool
    def search(query: str) -> str:
        """Search the corpus."""
        clock.t += tool_seconds
        return f"fact about {query}"

    def respond(_msgs):
        clock.t += 2.0
        out, i, o = replies.pop(0) if isinstance(replies, list) else replies()
        msg = AIMessage(out) if isinstance(out, str) else out
        return AIMessage(msg.content, tool_calls=msg.tool_calls, usage_metadata=usage(i, o))

    return ScriptedChatModel(respond=respond), [search]


def searching(q="langgraph"):
    return AIMessage("", tool_calls=[{"name": "search", "args": {"query": q}, "id": f"id-{q}", "type": "tool_call"}])


def loop():
    return searching(), 100, 20


class TestAccounting:
    def test_merge_usage_sums_per_node_without_mutating(self):
        left = {"agent": {"calls": 1, "input_tokens": 10}}
        right = {"agent": {"calls": 1, "input_tokens": 5, "output_tokens": 2}, "tools": {"calls": 1}}
        merged = merge_usage(left, right)
        assert merged == {"agent": {"calls": 2, "input_tokens": 15, "output_tokens": 2}, "tools": {"calls": 1}}
        assert left == {"agent": {"calls": 1, "input_tokens": 10}}

    def test_cost_of(self):
        assert cost_of(usage(1000, 200), (3.0, 15.0)) == approx(0.006)
        assert cost_of({}, (3.0, 15.0)) == 0

    def test_per_node_tokens_cost_and_latency(self):
        clock = Clock()
        model, tools = setup([(searching("a"), 100, 20), (searching("b"), 150, 30), ("Done.", 200, 40)], clock)
        out = build_graph(model, tools, clock=clock).invoke({"messages": [("user", "research")]})
        agent, tools_ = out["usage"]["agent"], out["usage"]["tools"]
        assert (agent["calls"], agent["input_tokens"], agent["output_tokens"]) == (3, 450, 90)
        assert agent["cost"] == approx((450 * 3.0 + 90 * 15.0) / 1e6)
        assert agent["seconds"] == approx(6.0) and tools_["seconds"] == approx(1.0) and tools_["calls"] == 2
        assert out["messages"][-1].content == "Done." and "stopped" not in out

    def test_run_summary(self):
        clock = Clock()
        model, tools = setup([(searching(), 100, 20), ("Done.", 200, 40)], clock)
        out = build_graph(model, tools, clock=clock).invoke({"messages": [("user", "research")]})
        s = summarize_run(out)
        assert s["total_tokens"] == 360 and s["steps"] == 2 and s["stopped"] is None
        assert s["cost"] == approx((300 * 3.0 + 60 * 15.0) / 1e6)
        assert s["latency_by_node"] == {"agent": approx(4.0), "tools": approx(0.5)}


class TestBudget:
    def test_step_budget_stops_with_a_partial_answer(self):
        clock = Clock()
        model, tools = setup(loop, clock)
        out = build_graph(model, tools, budget=Budget(max_steps=2), clock=clock).invoke({"messages": [("user", "x")]})
        assert out["stopped"] == "steps" and len(model.calls) == 2
        final = out["messages"][-1].content
        assert final.startswith("[stopped: steps") and "fact about langgraph" in final, "keep what was found"

    def test_token_budget_overshoots_by_at_most_one_call(self):
        clock = Clock()
        model, tools = setup(loop, clock)  # 120 tokens per call
        out = build_graph(model, tools, budget=Budget(max_tokens=250), clock=clock).invoke({"messages": [("user", "x")]})
        assert out["stopped"] == "tokens" and len(model.calls) == 3
        assert summarize_run(out)["total_tokens"] == 360

    def test_cost_budget(self):
        clock = Clock()
        model, tools = setup(loop, clock)  # 0.0006 USD per call at (3, 15)
        out = build_graph(model, tools, budget=Budget(max_cost=0.001), clock=clock).invoke({"messages": [("user", "x")]})
        assert out["stopped"] == "cost" and len(model.calls) == 2

    def test_under_budget_runs_normally(self):
        clock = Clock()
        model, tools = setup([(searching(), 100, 20), ("Done.", 100, 20)], clock)
        out = build_graph(model, tools, budget=Budget(max_steps=5, max_tokens=10_000), clock=clock).invoke(
            {"messages": [("user", "x")]})
        assert out["messages"][-1].content == "Done." and summarize_run(out)["stopped"] is None


class TestTelemetry:
    def test_custom_stream_events_match_the_accounting(self):
        clock = Clock()
        model, tools = setup(loop, clock)
        graph = build_graph(model, tools, budget=Budget(max_steps=2), clock=clock)
        events, final = [], None
        for mode, chunk in graph.stream({"messages": [("user", "x")]}, stream_mode=["custom", "values"]):
            if mode == "custom":
                events.append(chunk)
            else:
                final = chunk
        assert [e["event"] for e in events] == ["llm_call", "tool_call", "llm_call", "tool_call", "budget_stop"]
        assert events[0]["node"] == "agent" and events[0]["input_tokens"] == 100 and events[0]["seconds"] == approx(2.0)
        assert events[1]["tools"] == ["search"]
        assert events[-1]["reason"] == "steps"
        llm_tokens = sum(e["input_tokens"] + e["output_tokens"] for e in events if e["event"] == "llm_call")
        assert llm_tokens == summarize_run(final)["total_tokens"]
