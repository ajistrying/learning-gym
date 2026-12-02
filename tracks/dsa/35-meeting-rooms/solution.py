import heapq


def can_attend_all(meetings: list[tuple[int, int]]) -> bool:
    ordered = sorted(meetings)
    return all(ordered[i][1] <= ordered[i + 1][0] for i in range(len(ordered) - 1))


def min_rooms(meetings: list[tuple[int, int]]) -> int:
    ends, best = [], 0
    for start, end in sorted(meetings):
        if ends and ends[0] <= start:
            heapq.heappop(ends)
        heapq.heappush(ends, end)
        best = max(best, len(ends))
    return best
