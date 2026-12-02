import time

from exercise import count_islands, largest_island

LESSON = [
    "##..#",
    "#..##",
    ".....",
    ".##..",
]


def test_lesson_grid():
    assert count_islands(LESSON) == 3
    assert largest_island(LESSON) == 3


def test_empty_and_water_only():
    assert count_islands([]) == 0 and largest_island([]) == 0
    assert count_islands(["...", "..."]) == 0 and largest_island(["..."]) == 0


def test_diagonals_do_not_connect():
    grid = ["#.#", ".#.", "#.#"]
    assert count_islands(grid) == 5 and largest_island(grid) == 1


def test_single_row_and_column():
    assert count_islands(["#.##.###"]) == 3 and largest_island(["#.##.###"]) == 3
    assert count_islands(["#", "#", ".", "#"]) == 2


def test_ring_with_lake():
    grid = ["#####", "#...#", "#.#.#", "#...#", "#####"]
    assert count_islands(grid) == 2 and largest_island(grid) == 16


def test_does_not_mutate():
    grid = list(LESSON)
    count_islands(grid)
    assert grid == LESSON


def test_large_grid_without_recursion_errors():
    n = 300
    full = ["#" * n] * n
    snake = ["#" * n if r % 2 == 0 else ("." * (n - 1) + "#" if r % 4 == 1 else "#" + "." * (n - 1))
             for r in range(n)]
    start = time.perf_counter()
    assert count_islands(full) == 1 and largest_island(full) == n * n
    assert count_islands(snake) == 1
    assert largest_island(snake) == (n // 2) * n + n // 2
    assert time.perf_counter() - start < 2
