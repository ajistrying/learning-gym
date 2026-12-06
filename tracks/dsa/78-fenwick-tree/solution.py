class FenwickTree:
    def __init__(self, n: int):
        self._tree = [0] * (n + 1)  # 1-indexed: _tree[i] covers (i - lowbit(i), i]

    def add(self, i: int, delta: int) -> None:
        i += 1
        while i < len(self._tree):
            self._tree[i] += delta
            i += i & -i

    def prefix_sum(self, i: int) -> int:
        total = 0
        while i > 0:
            total += self._tree[i]
            i -= i & -i
        return total

    def range_sum(self, lo: int, hi: int) -> int:
        return self.prefix_sum(hi) - self.prefix_sum(lo)


def count_inversions(nums) -> int:
    rank = {v: r for r, v in enumerate(sorted(set(nums)))}
    seen = FenwickTree(len(rank))
    inversions = 0
    for count, x in enumerate(nums):
        r = rank[x]
        inversions += count - seen.prefix_sum(r + 1)  # earlier values strictly greater than x
        seen.add(r, 1)
    return inversions
