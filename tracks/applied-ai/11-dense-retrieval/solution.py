import math
import random

Vector = list[float]


def normalize(v: Vector) -> Vector:
    n = math.sqrt(sum(x * x for x in v))
    if n == 0:
        raise ValueError("cannot normalize a zero vector")
    return [x / n for x in v]


def cosine(a: Vector, b: Vector) -> float:
    return sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def _dot(a: Vector, b: Vector) -> float:
    return sum(x * y for x, y in zip(a, b))


def _rank(pairs, k):
    return sorted(pairs, key=lambda p: (-p[1], p[0]))[:k]


class FlatIndex:
    """Brute force: exact, O(n * dim) per query."""

    def __init__(self):
        self.ids: list[str] = []
        self.vectors: list[Vector] = []

    def add(self, ids: list[str], vectors: list[Vector]) -> None:
        if len(ids) != len(vectors):
            raise ValueError("ids and vectors must have the same length")
        self.ids += ids
        self.vectors += [normalize(v) for v in vectors]

    def __len__(self) -> int:
        return len(self.ids)

    def search(self, query: Vector, k: int = 10) -> list[tuple[str, float]]:
        q = normalize(query)
        return _rank(((i, _dot(q, v)) for i, v in zip(self.ids, self.vectors)), k)


class LSHIndex:
    """Random-hyperplane LSH: similar vectors tend to fall on the same side of random hyperplanes."""

    def __init__(self, dim: int, n_bits: int = 8, n_tables: int = 8, seed: int = 0):
        rng = random.Random(seed)
        self.planes = [[[rng.gauss(0, 1) for _ in range(dim)] for _ in range(n_bits)] for _ in range(n_tables)]
        self.tables: list[dict[int, list[int]]] = [{} for _ in range(n_tables)]
        self.ids: list[str] = []
        self.vectors: list[Vector] = []
        self.last_candidates = 0

    def _key(self, table: int, v: Vector) -> int:
        key = 0
        for plane in self.planes[table]:
            key = key << 1 | (_dot(plane, v) >= 0)
        return key

    def add(self, ids: list[str], vectors: list[Vector]) -> None:
        if len(ids) != len(vectors):
            raise ValueError("ids and vectors must have the same length")
        for id_, v in zip(ids, vectors):
            v = normalize(v)
            pos = len(self.ids)
            self.ids.append(id_)
            self.vectors.append(v)
            for t, table in enumerate(self.tables):
                table.setdefault(self._key(t, v), []).append(pos)

    def __len__(self) -> int:
        return len(self.ids)

    def search(self, query: Vector, k: int = 10) -> list[tuple[str, float]]:
        q = normalize(query)
        cand = set()
        for t, table in enumerate(self.tables):
            cand.update(table.get(self._key(t, q), ()))
        self.last_candidates = len(cand)
        return _rank(((self.ids[i], _dot(q, self.vectors[i])) for i in cand), k)


def recall_at_k(approx: list[str], exact: list[str]) -> float:
    return len(set(approx) & set(exact)) / len(exact) if exact else 1.0
