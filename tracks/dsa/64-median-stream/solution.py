import heapq
from collections import Counter


class MedianFinder:
    def __init__(self) -> None:
        self.low = []   # max-heap of the smaller half, stored negated
        self.high = []  # min-heap of the larger half

    def add(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))  # keeps every low <= every high
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))  # low holds the extra one

    def median(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2


def sliding_median(nums: list[int], k: int) -> list[float]:
    # Two heaps with lazy deletion: removed values are only discarded when they reach a top.
    low, high = [], []          # low is a negated max-heap
    gone = Counter()

    def prune(heap, sign):
        while heap and gone[sign * heap[0]]:
            gone[sign * heap[0]] -= 1
            heapq.heappop(heap)

    def median():
        return float(-low[0]) if k % 2 else (-low[0] + high[0]) / 2

    for x in nums[:k]:
        heapq.heappush(low, -x)
    for _ in range(k // 2):
        heapq.heappush(high, -heapq.heappop(low))
    out = [median()] if nums and k <= len(nums) else []
    for i in range(k, len(nums)):
        x, old = nums[i], nums[i - k]
        gone[old] += 1
        balance = -1 if old <= -low[0] else 1  # change in (valid low) - (valid high)
        if x <= -low[0]:
            heapq.heappush(low, -x)
            balance += 1
        else:
            heapq.heappush(high, x)
            balance -= 1
        if balance > 0:
            heapq.heappush(high, -heapq.heappop(low))
        elif balance < 0:
            heapq.heappush(low, -heapq.heappop(high))
        prune(low, -1)
        prune(high, 1)
        out.append(median())
    return out
