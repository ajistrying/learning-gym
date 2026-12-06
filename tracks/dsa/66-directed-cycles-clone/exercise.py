class Node:
    def __init__(self, val: int = 0, neighbors: list["Node"] | None = None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


WHITE, GRAY, BLACK = 0, 1, 2


def find_cycle(n: int, edges: list[tuple[int, int]]) -> list[int] | None:
    raise NotImplementedError


def has_cycle(n: int, edges: list[tuple[int, int]]) -> bool:
    raise NotImplementedError


def clone_graph(node: Node | None) -> Node | None:
    raise NotImplementedError
