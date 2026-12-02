import time

from exercise import distance_to_nearest_exit, shortest_steps

MAZE = [
    "S..#",
    "##.#",
    "...G",
]


def test_lesson_maze():
    assert shortest_steps(MAZE, (0, 0), (2, 3)) == 5
    assert shortest_steps(MAZE, (0, 0), (2, 0)) == 6
    assert shortest_steps(MAZE, (2, 3), (2, 3)) == 0


def test_unreachable():
    grid = ["..#..", "..#..", "..#.."]
    assert shortest_steps(grid, (0, 0), (2, 4)) == -1


def test_prefers_shortest_of_several_routes():
    grid = [
        ".....",
        ".###.",
        ".....",
    ]
    assert shortest_steps(grid, (1, 0), (1, 4)) == 6
    assert shortest_steps(grid, (0, 0), (2, 4)) == 6


def test_nearest_exit_example():
    assert distance_to_nearest_exit(["E..", ".#.", "..E"]) == [[0, 1, 2], [1, -1, 1], [2, 1, 0]]


def test_nearest_exit_unreachable_and_no_exits():
    assert distance_to_nearest_exit(["E#.", "##."]) == [[0, -1, -1], [-1, -1, -1]]
    assert distance_to_nearest_exit(["..", ".."]) == [[-1, -1], [-1, -1]]


def test_large_grid_is_linear():
    n = 300
    grid = ["." * n for _ in range(n)]
    start = time.perf_counter()
    assert shortest_steps(grid, (0, 0), (n - 1, n - 1)) == 2 * (n - 1)
    exits = ["E" + "." * (n - 2) + "E"] + ["." * n] * (n - 2) + ["E" + "." * (n - 2) + "E"]
    d = distance_to_nearest_exit(exits)
    assert d[n // 2][n // 2] == 2 * (n - 1 - n // 2) and d[0][1] == 1
    assert time.perf_counter() - start < 2
