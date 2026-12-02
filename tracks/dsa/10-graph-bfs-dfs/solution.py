from collections import deque


class Graph:
    def __init__(self):
        self.adj = {}

    def add_node(self, u) -> None:
        self.adj.setdefault(u, [])

    def add_edge(self, u, v) -> None:
        self.add_node(u)
        self.add_node(v)
        if v not in self.adj[u]:
            self.adj[u].append(v)
            if u != v:
                self.adj[v].append(u)

    def neighbors(self, u) -> list:
        return self.adj[u]

    def bfs(self, start) -> list:
        seen, order, queue = {start}, [], deque([start])
        while queue:
            u = queue.popleft()
            order.append(u)
            for v in self.adj[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        return order

    def dfs(self, start) -> list:
        seen, order, stack = set(), [], [start]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            order.append(u)
            stack.extend(reversed(self.adj[u]))
        return order

    def has_path(self, a, b) -> bool:
        return a in self.adj and b in self.bfs(a)

    def components(self) -> int:
        seen, count = set(), 0
        for u in self.adj:
            if u not in seen:
                count += 1
                seen.update(self.bfs(u))
        return count
