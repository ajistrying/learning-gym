class Graph:
    def __init__(self):
        self.adj = {}

    def add_node(self, u) -> None:
        raise NotImplementedError

    def add_edge(self, u, v) -> None:
        raise NotImplementedError

    def neighbors(self, u) -> list:
        raise NotImplementedError

    def bfs(self, start) -> list:
        raise NotImplementedError

    def dfs(self, start) -> list:
        raise NotImplementedError

    def has_path(self, a, b) -> bool:
        raise NotImplementedError

    def components(self) -> int:
        raise NotImplementedError
