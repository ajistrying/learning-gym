def _islands(grid: list[str]) -> list[int]:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    seen, sizes = set(), []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#" or (r, c) in seen:
                continue
            seen.add((r, c))
            stack, size = [(r, c)], 0
            while stack:
                y, x = stack.pop()
                size += 1
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == "#" and (ny, nx) not in seen:
                        seen.add((ny, nx))
                        stack.append((ny, nx))
            sizes.append(size)
    return sizes


def count_islands(grid: list[str]) -> int:
    return len(_islands(grid))


def largest_island(grid: list[str]) -> int:
    return max(_islands(grid), default=0)
