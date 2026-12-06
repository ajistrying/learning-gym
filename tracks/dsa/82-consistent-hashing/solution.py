import bisect
import hashlib


def stable_hash(key: str) -> int:
    """Deterministic 64-bit hash (unlike built-in hash(), which is salted per process)."""
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:8], "big")


class HashRing:
    def __init__(self, nodes=(), vnodes: int = 100):
        if vnodes < 1:
            raise ValueError("vnodes must be >= 1")
        self.vnodes = vnodes
        self._hashes = []  # sorted vnode positions
        self._owner = {}  # position -> physical node
        self._nodes = set()
        for node in nodes:
            self.add_node(node)

    def add_node(self, node: str) -> None:
        if node in self._nodes:
            raise ValueError(f"{node!r} already in ring")
        self._nodes.add(node)
        for i in range(self.vnodes):
            h = stable_hash(f"{node}#{i}")
            self._owner[h] = node
            bisect.insort(self._hashes, h)

    def remove_node(self, node: str) -> None:
        if node not in self._nodes:
            raise KeyError(node)
        self._nodes.remove(node)
        for i in range(self.vnodes):
            h = stable_hash(f"{node}#{i}")
            del self._owner[h]
            del self._hashes[bisect.bisect_left(self._hashes, h)]

    def _start(self, key: str) -> int:
        if not self._hashes:
            raise LookupError("ring is empty")
        return bisect.bisect_left(self._hashes, stable_hash(key)) % len(self._hashes)

    def get_node(self, key: str) -> str:
        return self._owner[self._hashes[self._start(key)]]

    def get_nodes(self, key: str, count: int) -> list[str]:
        start, out = self._start(key), []
        for j in range(len(self._hashes)):
            node = self._owner[self._hashes[(start + j) % len(self._hashes)]]
            if node not in out:
                out.append(node)
                if len(out) == count:
                    break
        return out

    def nodes(self) -> list[str]:
        return sorted(self._nodes)
