Vector = list[float]


def normalize(v: Vector) -> Vector:
    """Unit-length copy of v; ValueError for the zero vector."""
    raise NotImplementedError


def cosine(a: Vector, b: Vector) -> float:
    raise NotImplementedError


class FlatIndex:
    """Brute force: exact, O(n * dim) per query."""

    def __init__(self):
        self.ids: list[str] = []
        self.vectors: list[Vector] = []  # stored normalized

    def add(self, ids: list[str], vectors: list[Vector]) -> None:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def search(self, query: Vector, k: int = 10) -> list[tuple[str, float]]:
        raise NotImplementedError


class LSHIndex:
    """Random-hyperplane LSH: n_tables hash tables, each keyed by n_bits hyperplane signs."""

    def __init__(self, dim: int, n_bits: int = 8, n_tables: int = 8, seed: int = 0):
        self.last_candidates = 0  # how many vectors the last search() scored exactly
        raise NotImplementedError

    def add(self, ids: list[str], vectors: list[Vector]) -> None:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def search(self, query: Vector, k: int = 10) -> list[tuple[str, float]]:
        raise NotImplementedError


def recall_at_k(approx: list[str], exact: list[str]) -> float:
    """Fraction of the exact top-k ids that the approximate search also returned."""
    raise NotImplementedError
