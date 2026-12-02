from exercise import build_diagnoser, build_tutor_shared, build_tutor_wrapped, classify_error
from fakes import ScriptedChatModel

FAIL = "E   AssertionError: assert 3 == 4\nFAILED test_exercise.py::test_total"


def test_classify_error():
    assert classify_error("E     SyntaxError: invalid syntax") == "syntax"
    assert classify_error("ModuleNotFoundError: No module named 'x'") == "import"
    assert classify_error("raise NotImplementedError") == "not_started"
    assert classify_error(FAIL) == "wrong_result"
    assert classify_error("Timeout") == "other"
    assert classify_error("SyntaxError ... AssertionError") == "syntax"


def test_child_graph_alone():
    model = ScriptedChatModel(responses=["Your total is off by one."])
    out = build_diagnoser(model).invoke({"test_output": FAIL})
    assert out == {"test_output": FAIL, "error_kind": "wrong_result", "summary": "Your total is off by one."}
    prompt = model.calls[0][-1].content
    assert "wrong_result" in prompt and "assert 3 == 4" in prompt


def test_shared_keys_flow_between_parent_and_child():
    graph = build_tutor_shared(ScriptedChatModel(responses=["Off by one."]))
    out = graph.invoke({"lesson": "dataclasses", "test_output": FAIL})
    assert out == {"lesson": "dataclasses", "test_output": FAIL, "error_kind": "wrong_result", "summary": "Off by one."}
    assert "diagnose:classify" in graph.get_graph(xray=True).nodes


def test_wrapper_translates_schemas():
    graph = build_tutor_wrapped(ScriptedChatModel(responses=["You haven't started."]))
    out = graph.invoke({"lesson": "l", "code": "c", "test_output": "NotImplementedError"})
    assert out["diagnosis"] == "not_started: You haven't started."
    assert "error_kind" not in out and "summary" not in out, "child internals must not leak"
