import hashlib


def h(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def range_of(key: str, num_ranges: int) -> int:
    """Which of num_ranges equal slices of the 64-bit token space this key's token falls in."""
    token = int.from_bytes(h(key.encode())[:8], "big")
    return token * num_ranges >> 64


class MerkleTree:
    def __init__(self, data: dict, num_ranges: int):
        if num_ranges < 1 or num_ranges & (num_ranges - 1):
            raise ValueError("num_ranges must be a power of two")
        self.num_ranges = num_ranges
        self.ranges = [{} for _ in range(num_ranges)]
        for key, value in data.items():
            self.ranges[range_of(key, num_ranges)][key] = value
        # Heap layout: nodes[1] is the root, children of i are 2i and 2i+1, leaf r is nodes[num_ranges + r].
        self.nodes = [b""] * (2 * num_ranges)
        for r in range(num_ranges):
            self.nodes[num_ranges + r] = self._leaf_hash(r)
        for i in range(num_ranges - 1, 0, -1):
            self.nodes[i] = h(self.nodes[2 * i] + self.nodes[2 * i + 1])

    def _leaf_hash(self, r: int) -> bytes:
        return h(repr(sorted(self.ranges[r].items())).encode())

    @property
    def root(self) -> bytes:
        return self.nodes[1]

    def _rehash_path(self, r: int) -> None:
        i = self.num_ranges + r
        self.nodes[i] = self._leaf_hash(r)
        while i > 1:
            i //= 2
            self.nodes[i] = h(self.nodes[2 * i] + self.nodes[2 * i + 1])

    def set(self, key: str, value: str) -> None:
        r = range_of(key, self.num_ranges)
        self.ranges[r][key] = value
        self._rehash_path(r)

    def delete(self, key: str) -> None:
        r = range_of(key, self.num_ranges)
        del self.ranges[r][key]
        self._rehash_path(r)


def diff(a: MerkleTree, b: MerkleTree) -> tuple[list[int], int]:
    if a.num_ranges != b.num_ranges:
        raise ValueError("trees cover different range layouts")
    n, out, comparisons = a.num_ranges, [], 1
    if a.nodes[1] == b.nodes[1]:
        return out, comparisons
    stack = [1]  # nodes known to differ
    while stack:
        i = stack.pop()
        if i >= n:
            out.append(i - n)
            continue
        for child in (2 * i + 1, 2 * i):
            comparisons += 1
            if a.nodes[child] != b.nodes[child]:
                stack.append(child)
    return sorted(out), comparisons
