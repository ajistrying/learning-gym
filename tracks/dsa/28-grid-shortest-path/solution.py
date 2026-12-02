from collections import deque


def _bfs(grid: list[str], sources: list[tuple[int, int]]) -> list[list[int]]:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    dist = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for r, c in sources:
        dist[r][c] = 0
        queue.append((r, c))
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist


def shortest_steps(grid: list[str], start: tuple[int, int], goal: tuple[int, int]) -> int:
    return _bfs(grid, [start])[goal[0]][goal[1]]


def distance_to_nearest_exit(grid: list[str]) -> list[list[int]]:
    exits = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "E"]
    return _bfs(grid, exits)
