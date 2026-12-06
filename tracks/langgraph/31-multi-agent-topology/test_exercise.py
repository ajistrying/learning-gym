import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from exercise import Result, build_handoffs, build_supervisor, make_handoff_tool, run
from fakes import ScriptedChatModel

QUESTION = "A weekend in Lisbon: what's the weather and the flight price?"
ANSWER = "Lisbon: sunny, 24C; flights EUR 120 return."


def call(*calls):
    return AIMessage("", tool_calls=[{"name": n, "args": a, "id": f"call_{n}", "type": "tool_call"} for n, a in calls])


def travel_model(loop_forever=False):
    """Plays every role, chosen by the system prompt. Each role acts on what it can see in its messages."""

    def respond(msgs):
        system, seen = msgs[0].content, {m.name for m in msgs if isinstance(m, ToolMessage)}
        if system.startswith("You are a travel"):  # single agent: both tools in parallel, then answer
            if "get_weather" not in seen:
                return call(("get_weather", {"city": "Lisbon"}), ("get_flight_price", {"city": "Lisbon"}))
            return ANSWER
        if system.startswith("You coordinate"):  # supervisor: Route via structured output
            done = {m.name for m in msgs if isinstance(m, AIMessage)}
            nxt = "weather" if loop_forever or "weather" not in done else "flights" if "flights" not in done else "FINISH"
            return call(("Route", {"next": nxt, "answer": ANSWER if nxt == "FINISH" else ""}))
        if "weather specialist" in system:
            if "get_weather" not in seen:
                return call(("get_weather", {"city": "Lisbon"}))
            if "transfer_to_flights" in system and "transfer_to_flights" not in seen:
                return call(("transfer_to_flights", {}))
            return "Sunny, 24C."
        if "flights specialist" in system:
            if "get_flight_price" not in seen:
                return call(("get_flight_price", {"city": "Lisbon"}))
            return ANSWER if "transfer_to" in system else "EUR 120 return."
        raise AssertionError(f"unexpected prompt: {system}")

    return ScriptedChatModel(respond=respond)


@pytest.mark.parametrize("topology", ["single", "supervisor", "handoffs"])
def test_every_topology_answers_through_one_interface(topology):
    result = run(topology, travel_model(), QUESTION)
    assert isinstance(result, Result) and result.answer == ANSWER


def test_unknown_topology():
    with pytest.raises(ValueError):
        run("swarm-of-swarms", travel_model(), QUESTION)


def test_single_agent_is_cheapest():
    model = travel_model()
    result = run("single", model, QUESTION)
    assert (result.llm_calls, result.hops) == (2, ["assistant"])
    assert result.llm_calls == len(model.calls), "count calls with a callback, not with the fake"
    assert set(model.bound_tools) == {"get_weather", "get_flight_price"}


def test_supervisor_costs_and_hops():
    result = run("supervisor", travel_model(), QUESTION)
    assert result.hops == ["supervisor", "weather", "supervisor", "flights", "supervisor"]
    assert result.llm_calls == 7, "3 routing calls + 2 calls per specialist"


def test_supervisor_specialists_have_private_scratchpads():
    model = travel_model()
    run("supervisor", model, QUESTION)
    specialist_calls = [c for c in model.calls if "specialist" in c[0].content]
    assert specialist_calls and all(c[1].content == QUESTION for c in specialist_calls)
    assert not any(isinstance(m, ToolMessage) and m.name == "get_weather"
                   for c in specialist_calls if "flights" in c[0].content for m in c), "flights never sees weather's work"
    router_calls = [c for c in model.calls if c[0].content.startswith("You coordinate")]
    assert not any(isinstance(m, ToolMessage) for c in router_calls for m in c), \
        "the supervisor sees each specialist's final line, not its tool chatter"


def test_supervisor_turn_budget():
    model = travel_model(loop_forever=True)
    graph = build_supervisor(model, max_turns=2)
    out = graph.invoke({"messages": [HumanMessage(QUESTION)], "hops": []})
    assert out["hops"].count("weather") == 2 and out["messages"][-1].name == "supervisor"


def test_handoffs_costs_and_hops():
    result = run("handoffs", travel_model(), QUESTION)
    assert (result.llm_calls, result.hops) == (4, ["weather", "flights"])


def test_handoffs_share_one_valid_conversation():
    model = travel_model()
    out = build_handoffs(model).invoke({"messages": [HumanMessage(QUESTION)], "hops": ["weather"]})
    flights_first_call = next(c for c in model.calls if "flights specialist" in c[0].content)
    assert any(isinstance(m, ToolMessage) and m.name == "get_weather" for m in flights_first_call), \
        "the flights agent inherits the weather agent's work"
    answered = {m.tool_call_id for m in out["messages"] if isinstance(m, ToolMessage)}
    asked = {tc["id"] for m in out["messages"] if isinstance(m, AIMessage) for tc in m.tool_calls}
    assert asked == answered, "every tool call (handoffs included) has its ToolMessage"


def test_handoff_tool_is_a_plain_tool_to_the_llm():
    handoff = make_handoff_tool("flights")
    assert handoff.name == "transfer_to_flights"
    assert handoff.tool_call_schema.model_json_schema().get("properties", {}) == {}, \
        "state and tool_call_id are injected, the LLM sends no arguments"
