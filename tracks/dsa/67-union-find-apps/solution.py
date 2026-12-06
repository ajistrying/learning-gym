class DSU:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x: int) -> int:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True


def count_components(n: int, edges: list[tuple[int, int]]) -> int:
    dsu = DSU(n)
    return n - sum(dsu.union(u, v) for u, v in edges)


def redundant_connection(edges: list[tuple[int, int]]) -> tuple[int, int]:
    dsu = DSU(len(edges) + 1)
    for u, v in edges:
        if not dsu.union(u, v):
            return (u, v)
    raise ValueError("no redundant edge")


def accounts_merge(accounts: list[list[str]]) -> list[list[str]]:
    dsu = DSU(len(accounts))
    owner = {}  # email -> first account index that listed it
    for i, (_, *emails) in enumerate(accounts):
        for email in emails:
            dsu.union(i, owner.setdefault(email, i))
    groups = {}
    for email, i in owner.items():
        groups.setdefault(dsu.find(i), []).append(email)
    return [[accounts[root][0], *sorted(emails)] for root, emails in groups.items()]
