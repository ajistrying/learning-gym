from exercise import build_graph, count, normalize, tokenize


def test_nodes_return_only_their_key():
    assert normalize({"text": "  Hello   World \n"}) == {"text": "hello world"}
    assert tokenize({"text": "hello world", "count": 99}) == {"words": ["hello", "world"]}
    assert tokenize({"text": ""}) == {"words": []}
    assert count({"words": ["a", "b", "c"]}) == {"count": 3}


def test_pipeline_end_to_end():
    out = build_graph().invoke({"text": "  The QUICK  brown fox "})
    assert out == {"text": "the quick brown fox", "words": ["the", "quick", "brown", "fox"], "count": 4}


def test_graph_shape():
    g = build_graph().get_graph()
    assert {"normalize", "tokenize", "count"} <= set(g.nodes)
    edges = {(e.source, e.target) for e in g.edges}
    assert ("__start__", "normalize") in edges
    assert ("normalize", "tokenize") in edges
    assert ("tokenize", "count") in edges
    assert ("count", "__end__") in edges
