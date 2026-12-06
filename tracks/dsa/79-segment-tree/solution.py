class SegmentTree:
    def __init__(self, values, combine, identity):
        self._n = n = len(values)
        self._combine, self._identity = combine, identity
        # iterative layout: leaves at [n, 2n), node i = combine(node 2i, node 2i+1)
        self._tree = [identity] * n + list(values)
        for i in range(n - 1, 0, -1):
            self._tree[i] = combine(self._tree[2 * i], self._tree[2 * i + 1])

    def __len__(self) -> int:
        return self._n

    def update(self, i: int, value) -> None:
        t, f = self._tree, self._combine
        i += self._n
        t[i] = value
        while i > 1:
            i //= 2
            t[i] = f(t[2 * i], t[2 * i + 1])

    def query(self, lo: int, hi: int):
        t, f = self._tree, self._combine
        left = right = self._identity  # two accumulators keep the order for non-commutative ops
        lo += self._n
        hi += self._n
        while lo < hi:
            if lo & 1:
                left = f(left, t[lo])
                lo += 1
            if hi & 1:
                hi -= 1
                right = f(t[hi], right)
            lo //= 2
            hi //= 2
        return f(left, right)
