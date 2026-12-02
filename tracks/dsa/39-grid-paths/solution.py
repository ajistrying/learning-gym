def count_paths(grid: list[str]) -> int:
    cols = len(grid[0])
    row = [0] * cols
    row[0] = 1
    for line in grid:
        for c in range(cols):
            if line[c] == "#":
                row[c] = 0
            elif c > 0:
                row[c] += row[c - 1]
    return row[-1]


def min_path_cost(costs: list[list[int]]) -> int:
    inf = float("inf")
    row = [inf] * len(costs[0])
    row[0] = 0
    for line in costs:
        for c, v in enumerate(line):
            row[c] = v + min(row[c], row[c - 1] if c > 0 else inf)
    return row[-1]
