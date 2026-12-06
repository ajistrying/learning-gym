import typing

from exercise import PrivateState, build_graph, compose, extract, normalize


def test_nodes():
    assert normalize({"question": "  What is   LangGraph? "}) == {"normalized": "what is langgraph"}
    assert extract({"normalized": "how do reducers merge updates"}) == {"keywords": ["reducers", "merge", "updates"]}
    assert compose({"keywords": ["a1", "b2"]}) == {"answer": "You asked about: a1, b2", "keyword_count": 2}


def test_public_contract_is_only_input_and_output():
    out = build_graph().invoke({"question": "Why do reducers exist?"})
    assert out == {"answer": "You asked about: reducers, exist", "keyword_count": 2}, \
        "invoke must return only the OutputState keys"


def test_input_schema_filters_what_callers_can_set():
    graph = build_graph()
    assert set(graph.get_input_jsonschema()["properties"]) == {"question"}
    assert set(graph.get_output_jsonschema()["properties"]) == {"answer", "keyword_count"}
    # a caller can't smuggle in internal fields: keys outside InputState are ignored
    out = graph.invoke({"question": "What is state?", "normalized": "hacked", "keyword_count": 99})
    assert out == {"answer": "You asked about: state", "keyword_count": 1}


def test_private_channel_exists_internally():
    assert typing.get_type_hints(compose)["state"] is PrivateState, \
        "compose must declare PrivateState as its input; that is what creates the `keywords` channel"
    steps = list(build_graph().stream({"question": "What is a channel?"}, stream_mode="updates"))
    assert steps == [
        {"normalize": {"normalized": "what is a channel"}},
        {"extract": {"keywords": ["channel"]}},
        {"compose": {"answer": "You asked about: channel", "keyword_count": 1}},
    ]
