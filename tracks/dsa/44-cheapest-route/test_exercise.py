import random
import time

from exercise import cheapest_route


def route_cost(graph, path):
    total = 0
    for u, v in zip(path, path[1:]):
        options = [w for n, w in graph.get(u, []) if n == v]
        assert options, f"no edge {u} -> {v}"
        total += min(options)
    return total


def check(graph, start, goal, expected_cost):
    got = cheapest_route(graph, start, goal)
    if expected_cost is None:
        assert got is None
        return
    cost, path = got
    assert cost == expected_cost
    assert path[0] == start and path[-1] == goal
    assert route_cost(graph, path) == cost


def test_example():
    g = {"A": [("B", 2), ("C", 1)], "B": [("D", 2)], "C": [("D", 3)]}
    check(g, "A", "D", 4)


def test_cheaper_longer_route_wins():
    g = {"S": [("T", 10), ("a", 1)], "a": [("b", 1)], "b": [("c", 1)], "c": [("T", 1)]}
    assert cheapest_route(g, "S", "T") == (4, ["S", "a", "b", "c", "T"])


def test_start_is_goal_and_unreachable():
    g = {"A": [("B", 1)], "C": [("A", 1)]}
    assert cheapest_route(g, "A", "A") == (0, ["A"])
    assert cheapest_route(g, "A", "C") is None
    assert cheapest_route(g, "B", "A") is None  # B has no key in the graph
    assert cheapest_route({}, "X", "Y") is None


def test_random_against_floyd_warshall():
    rng = random.Random(38)
    for _ in range(80):
        names = [f"n{i}" for i in range(rng.randint(2, 8))]
        g = {}
        for _ in range(rng.randint(0, 20)):
            g.setdefault(rng.choice(names), []).append((rng.choice(names), rng.randint(0, 9)))
        inf = float("inf")
        d = {(a, b): (0 if a == b else inf) for a in names for b in names}
        for u, outs in g.items():
            for v, w in outs:
                d[u, v] = min(d[u, v], w)
        for k in names:
            for a in names:
                for b in names:
                    d[a, b] = min(d[a, b], d[a, k] + d[k, b])
        s, t = rng.choice(names), rng.choice(names)
        check(g, s, t, None if d[s, t] == inf else d[s, t])


def test_early_exit_on_big_graph():
    # Everything past "gate" is farther than the goal. Exploring it costs 200k heap pushes and pops
    # (~0.2s+); a one-off O(V + E) setup pass over the graph (~0.03s) is still allowed.
    rng = random.Random(39)
    g = {"v0": [("goal", 1), ("gate", 5)], "gate": [(f"x{i}", rng.randint(1, 1000)) for i in range(200_000)]}
    start = time.perf_counter()
    assert cheapest_route(g, "v0", "goal") == (1, ["v0", "goal"])
    assert time.perf_counter() - start < 0.1, "stop as soon as the goal is popped"
