import time

from exercise import Graph


def lesson_graph():
    g = Graph()
    for u, v in [("A", "B"), ("A", "C"), ("B", "D"), ("D", "E")]:
        g.add_edge(u, v)
    return g


def test_adjacency():
    g = lesson_graph()
    g.add_edge("A", "B")  # duplicate
    assert g.neighbors("A") == ["B", "C"]
    assert g.neighbors("D") == ["B", "E"]
    assert g.adj["E"] == ["D"]


def test_bfs_and_dfs_order():
    g = lesson_graph()
    assert g.bfs("A") == ["A", "B", "C", "D", "E"]
    assert g.dfs("A") == ["A", "B", "D", "E", "C"]
    assert g.dfs("E") == ["E", "D", "B", "A", "C"]


def test_cycle_terminates():
    g = Graph()
    for u, v in [(1, 2), (2, 3), (3, 1), (3, 4)]:
        g.add_edge(u, v)
    assert g.bfs(1) == [1, 2, 3, 4]
    assert g.dfs(1) == [1, 2, 3, 4]


def test_isolated_node_and_components():
    g = lesson_graph()
    g.add_node("Z")
    g.add_edge("X", "Y")
    assert g.bfs("Z") == ["Z"] and g.dfs("Z") == ["Z"]
    assert g.components() == 3
    assert g.has_path("A", "E") and not g.has_path("A", "X") and g.has_path("Z", "Z")
    assert Graph().components() == 0


def test_large_line_graph_is_linear():
    g = Graph()
    n = 50_000
    for i in range(n - 1):
        g.add_edge(i, i + 1)
    start = time.perf_counter()
    assert g.bfs(0)[-1] == n - 1
    assert g.dfs(0)[-1] == n - 1  # deep: recursion would overflow, use an explicit stack
    assert g.components() == 1
    assert time.perf_counter() - start < 1.5
