import pytest
from anthropic.types import ToolUseBlock

import replay
from exercise import TOOLS, MaxIterationsExceeded, execute_tool_calls, run_agent
from replay import ReplayClient, load

live = pytest.mark.skipif(not replay.LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")


def tool_use(name, input, id="toolu_test"):
    return ToolUseBlock.model_validate({"id": id, "name": name, "input": input, "type": "tool_use"})


def test_tool_definitions():
    by_name = {t["name"]: t for t in TOOLS}
    assert set(by_name) == {"get_weather", "to_fahrenheit"}
    for t in TOOLS:
        assert t["description"].strip(), "the description is how the model decides when to call a tool"
        assert t["input_schema"]["type"] == "object"
    schema = by_name["to_fahrenheit"]["input_schema"]
    assert schema["properties"]["celsius"]["type"] == "number" and schema["required"] == ["celsius"]


def test_execute_parallel_tool_calls_keeps_ids():
    content = load("parallel_1").content  # real response: two get_weather calls in ONE assistant turn
    results = execute_tool_calls(content)
    assert [r["tool_use_id"] for r in results] == [b.id for b in content]
    assert [r["type"] for r in results] == ["tool_result", "tool_result"]
    assert "light rain" in results[0]["content"] and "sunny" in results[1]["content"]
    assert not any(r.get("is_error") for r in results)


def test_tool_errors_become_is_error_results():
    results = execute_tool_calls([tool_use("get_weather", {"city": "Atlantis"}, "a"),
                                  tool_use("launch_rocket", {}, "b"),
                                  tool_use("to_fahrenheit", {"celsius": 100}, "c")])
    assert [r["tool_use_id"] for r in results] == ["a", "b", "c"]
    assert results[0]["is_error"] is True and "Atlantis" in results[0]["content"]
    assert results[1]["is_error"] is True and "launch_rocket" in results[1]["content"]
    assert results[2]["content"] == "212.0F" and not results[2].get("is_error")


def test_non_tool_blocks_are_skipped():
    content = load("parallel_2").content  # final answer: text only
    assert execute_tool_calls(content) == []


def test_loop_runs_parallel_tools_then_answers():
    client = ReplayClient("parallel_1", "parallel_2")
    result = run_agent(client, "What's the weather in Paris and in Tokyo right now? One short sentence.")
    assert result.text == load("parallel_2").content[0].text
    assert result.stop_reason == "end_turn" and result.iterations == 2
    assert len(client.requests) == 2
    first = client.requests[0]
    assert first["tools"] == TOOLS and first["model"] == "claude-haiku-5-5" and first["max_tokens"] > 0
    user, assistant, results = client.requests[1]["messages"][:3]
    assert user["role"] == "user"
    assert assistant["role"] == "assistant"
    assert list(assistant["content"]) == list(load("parallel_1").content), \
        "append the assistant turn exactly as returned (all blocks, in order)"
    assert results["role"] == "user"
    assert [r["tool_use_id"] for r in results["content"]] == [b.id for b in load("parallel_1").content], \
        "both tool results go back together, in ONE user message"


def test_loop_feeds_errors_back_and_recovers():
    client = ReplayClient("error_1", "error_2")
    result = run_agent(client, "What's the weather in Atlantis? One short sentence.")
    tool_results = client.requests[1]["messages"][2]["content"]
    assert len(tool_results) == 1 and tool_results[0]["is_error"] is True
    assert tool_results[0]["tool_use_id"] == load("error_1").content[0].id
    assert "Atlantis" in result.text and result.stop_reason == "end_turn"


def test_max_iteration_guard():
    client = ReplayClient("parallel_1", "parallel_1", "parallel_1")  # a model that never stops calling tools
    with pytest.raises(MaxIterationsExceeded):
        run_agent(client, "loop forever", max_iterations=2)
    assert len(client.requests) == 2


def test_other_stop_reasons_end_the_loop():
    truncated = load("parallel_2").model_copy(update={"stop_reason": "max_tokens"})
    client = ReplayClient(truncated)
    result = run_agent(client, "hi")
    assert result.stop_reason == "max_tokens" and result.iterations == 1 and len(client.requests) == 1


@live
def test_live_tool_loop():
    result = run_agent(replay.live_client(), "What's the weather in Lima, in Fahrenheit? One short sentence.",
                       model=replay.LIVE_MODEL)
    assert result.stop_reason == "end_turn" and result.iterations >= 2
    assert "60.8" in result.text or "61" in result.text
