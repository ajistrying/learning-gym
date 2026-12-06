class Node:
    def __init__(self, val: int = 0, neighbors: list["Node"] | None = None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


WHITE, GRAY, BLACK = 0, 1, 2


def find_cycle(n: int, edges: list[tuple[int, int]]) -> list[int] | None:
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    color = [WHITE] * n
    pos = [-1] * n  # index of a GRAY node on the current path
    for s in range(n):
        if color[s] != WHITE:
            continue
        color[s], pos[s] = GRAY, 0
        path, its = [s], [iter(adj[s])]
        while its:
            v = next(its[-1], None)
            if v is None:
                u = path.pop()
                its.pop()
                color[u] = BLACK
            elif color[v] == GRAY:
                return path[pos[v]:]
            elif color[v] == WHITE:
                color[v], pos[v] = GRAY, len(path)
                path.append(v)
                its.append(iter(adj[v]))
    return None


def has_cycle(n: int, edges: list[tuple[int, int]]) -> bool:
    return find_cycle(n, edges) is not None


def clone_graph(node: Node | None) -> Node | None:
    if node is None:
        return None
    copies = {node: Node(node.val)}
    stack = [node]
    while stack:
        u = stack.pop()
        for v in u.neighbors:
            if v not in copies:
                copies[v] = Node(v.val)
                stack.append(v)
            copies[u].neighbors.append(copies[v])
    return copies[node]
