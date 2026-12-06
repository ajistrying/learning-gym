import heapq
from collections import Counter


def reorganize(s: str) -> str:
    heap = [(-count, ch) for ch, count in Counter(s).items()]  # max-heap by count
    heapq.heapify(heap)
    out = []
    held = None  # the char just used; it sits out one turn
    while heap:
        neg, ch = heapq.heappop(heap)
        out.append(ch)
        if held:
            heapq.heappush(heap, held)
        held = (neg + 1, ch) if neg + 1 < 0 else None
    return "" if held else "".join(out)


def k_closest(points: list[tuple[int, int]], k: int) -> list[tuple[int, int]]:
    heap = []  # max-heap (negated keys) of the k best so far
    for x, y in points:
        key = (-(x * x + y * y), -x, -y)
        if len(heap) < k:
            heapq.heappush(heap, key)
        elif key > heap[0]:
            heapq.heapreplace(heap, key)
    return [(-nx, -ny) for _, nx, ny in sorted(heap, reverse=True)]
