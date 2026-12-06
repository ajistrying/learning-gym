def largest_rectangle(heights: list[int]) -> int:
    stack = []  # indices with increasing heights
    best = 0
    for i, h in enumerate(heights + [0]):  # sentinel 0 flushes the stack at the end
        while stack and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            left = stack[-1] if stack else -1
            best = max(best, height * (i - left - 1))
        stack.append(i)
    return best


def maximal_rectangle(grid: list[str]) -> int:
    if not grid:
        return 0
    bars = [0] * len(grid[0])
    best = 0
    for row in grid:
        bars = [b + 1 if c == "1" else 0 for b, c in zip(bars, row)]
        best = max(best, largest_rectangle(bars))
    return best
