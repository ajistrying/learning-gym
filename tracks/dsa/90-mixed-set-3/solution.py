import heapq

MOD = 1_000_000_007


def longest_stretch(log, k: int) -> int:
    counts, left, best = {}, 0, 0
    for right, user in enumerate(log):
        counts[user] = counts.get(user, 0) + 1
        while len(counts) > k:
            gone = log[left]
            counts[gone] -= 1
            if counts[gone] == 0:
                del counts[gone]
            left += 1
        best = max(best, right - left + 1)
    return best


def decode_count(digits: str) -> int:
    prev, cur = 1, 1 if digits[0] != "0" else 0  # ways for prefixes of length i-1 and i
    for i in range(1, len(digits)):
        nxt = cur if digits[i] != "0" else 0
        if 10 <= int(digits[i - 1:i + 1]) <= 26:
            nxt += prev
        prev, cur = cur, nxt % MOD
    return cur


def least_effort(heights) -> int:
    rows, cols = len(heights), len(heights[0])
    best = [[float("inf")] * cols for _ in range(rows)]
    best[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        effort, r, c = heapq.heappop(heap)
        if (r, c) == (rows - 1, cols - 1):
            return effort
        if effort > best[r][c]:
            continue  # stale entry
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols:
                e = max(effort, abs(heights[nr][nc] - heights[r][c]))
                if e < best[nr][nc]:
                    best[nr][nc] = e
                    heapq.heappush(heap, (e, nr, nc))
    return 0
