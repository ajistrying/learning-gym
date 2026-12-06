class DSU:
    """Write your own union-find here (exercise 11 is the reference), then use it below."""

    def __init__(self, n: int):
        raise NotImplementedError

    def find(self, x: int) -> int:
        raise NotImplementedError

    def union(self, a: int, b: int) -> bool:
        raise NotImplementedError


def count_components(n: int, edges: list[tuple[int, int]]) -> int:
    raise NotImplementedError


def redundant_connection(edges: list[tuple[int, int]]) -> tuple[int, int]:
    raise NotImplementedError


def accounts_merge(accounts: list[list[str]]) -> list[list[str]]:
    raise NotImplementedError
