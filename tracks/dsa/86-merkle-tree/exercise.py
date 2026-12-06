import hashlib


def h(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def range_of(key: str, num_ranges: int) -> int:
    """Which of num_ranges equal slices of the 64-bit token space this key's token falls in."""
    token = int.from_bytes(h(key.encode())[:8], "big")
    return token * num_ranges >> 64


class MerkleTree:
    def __init__(self, data: dict, num_ranges: int):
        raise NotImplementedError

    @property
    def root(self) -> bytes:
        raise NotImplementedError

    def set(self, key: str, value: str) -> None:
        raise NotImplementedError

    def delete(self, key: str) -> None:
        raise NotImplementedError


def diff(a: MerkleTree, b: MerkleTree) -> tuple[list[int], int]:
    raise NotImplementedError
