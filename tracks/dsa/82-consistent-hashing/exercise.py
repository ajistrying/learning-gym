import bisect  # noqa: F401  (you will want bisect_left / insort)
import hashlib


def stable_hash(key: str) -> int:
    """Deterministic 64-bit hash (unlike built-in hash(), which is salted per process)."""
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:8], "big")


class HashRing:
    def __init__(self, nodes=(), vnodes: int = 100):
        raise NotImplementedError

    def add_node(self, node: str) -> None:
        raise NotImplementedError

    def remove_node(self, node: str) -> None:
        raise NotImplementedError

    def get_node(self, key: str) -> str:
        raise NotImplementedError

    def get_nodes(self, key: str, count: int) -> list[str]:
        raise NotImplementedError

    def nodes(self) -> list[str]:
        raise NotImplementedError
