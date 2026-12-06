def max_bookings(requests) -> int:
    count, free_at = 0, float("-inf")
    for start, end in sorted(requests, key=lambda r: r[1]):  # earliest finish leaves the most room
        if start >= free_at:
            count += 1
            free_at = end
    return count


def first_redundant_cable(n: int, cables):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]  # path halving keeps trees shallow
            x = parent[x]
        return x

    for a, b in cables:
        ra, rb = find(a), find(b)
        if ra == rb:
            return (a, b)
        parent[ra] = rb
    return None


def can_interleave(a: str, b: str, merged: str) -> bool:
    if len(a) + len(b) != len(merged):
        return False
    # ok[j]: can a[:i] and b[:j] form merged[:i + j], for the current row i
    ok = [True] * (len(b) + 1)
    for j in range(1, len(b) + 1):
        ok[j] = ok[j - 1] and b[j - 1] == merged[j - 1]
    for i in range(1, len(a) + 1):
        ok[0] = ok[0] and a[i - 1] == merged[i - 1]
        for j in range(1, len(b) + 1):
            ok[j] = (ok[j] and a[i - 1] == merged[i + j - 1]) or (ok[j - 1] and b[j - 1] == merged[i + j - 1])
    return ok[len(b)]
