from collections import deque


def longest_consecutive_run(nums) -> int:
    values, best = set(nums), 0
    for v in values:
        if v - 1 not in values:  # only start counting at the beginning of a run
            end = v
            while end + 1 in values:
                end += 1
            best = max(best, end - v + 1)
    return best


def minutes_to_infect(grid) -> int:
    rows, cols = len(grid), len(grid[0]) if grid else 0
    queue = deque((r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#")
    healthy = sum(row.count("o") for row in grid)
    infected_at = {cell: 0 for cell in queue}
    minutes = 0
    while queue and healthy:
        r, c = queue.popleft()
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "o" and (nr, nc) not in infected_at:
                infected_at[nr, nc] = minutes = infected_at[r, c] + 1
                healthy -= 1
                queue.append((nr, nc))
    return -1 if healthy else minutes


def min_disc_length(tracks, discs: int) -> int:
    def discs_needed(cap):
        used, load = 1, 0
        for t in tracks:
            if load + t > cap:
                used, load = used + 1, 0
            load += t
        return used

    lo, hi = max(tracks), sum(tracks)
    while lo < hi:
        mid = (lo + hi) // 2
        if discs_needed(mid) <= discs:
            hi = mid
        else:
            lo = mid + 1
    return lo
