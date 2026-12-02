from exercise import build_graph, merge_unique


def test_merge_unique():
    left, right = ["a", "b"], ["b", "c", "a", "d"]
    assert merge_unique(left, right) == ["a", "b", "c", "d"]
    assert left == ["a", "b"] and right == ["b", "c", "a", "d"], "do not mutate the inputs"
    assert merge_unique(None, ["x", "x"]) == ["x"]
    assert merge_unique(["y"], None) == ["y"]


def test_parallel_branches_merge_through_reducers():
    out = build_graph().invoke({"text": "teh cat sat", "log": [], "total": 0, "tags": []})
    assert out["total"] == 1 + 3
    assert sorted(out["log"][:2]) == ["spell_check", "word_stats"]
    assert out["log"][-1] == "join" and len(out["log"]) == 3
    assert out["tags"][0] == "checked"
    assert sorted(out["tags"]) == ["checked", "stats", "typo"]


def test_input_goes_through_reducers_too():
    out = build_graph().invoke({"text": "fine text", "log": ["start"], "total": 10, "tags": ["stats"]})
    assert out["log"][0] == "start" and out["total"] == 10 + 1 + 2
    assert sorted(out["tags"]) == ["checked", "stats"]


def test_branches_run_in_parallel():
    g = build_graph().get_graph()
    edges = {(e.source, e.target) for e in g.edges}
    assert ("__start__", "spell_check") in edges and ("__start__", "word_stats") in edges
