def count_square(n: int) -> int:
    return n * n


def count_triangle(n: int) -> int:
    return n * (n - 1) // 2 if n > 0 else 0


def count_halving(n: int) -> int:
    return max(n.bit_length() - 1, 0)


def classify(f) -> str:
    ratio = f(2000) / f(1000)
    if ratio < 1.05:
        return "O(1)"
    if ratio < 1.5:
        return "O(log n)"
    if ratio < 3:
        return "O(n)"
    return "O(n^2)"
