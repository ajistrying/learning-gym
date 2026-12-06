def can_break(s: str, words: list[str]) -> bool:
    vocab = set(words)
    lengths = {len(w) for w in vocab}
    ok = [True] + [False] * len(s)  # ok[i] = s[:i] can be split into words
    for i in range(1, len(s) + 1):
        ok[i] = any(L <= i and ok[i - L] and s[i - L:i] in vocab for L in lengths)
    return ok[len(s)]


def all_breaks(s: str, words: list[str]) -> list[str]:
    vocab = set(words)
    lengths = {len(w) for w in vocab}
    n = len(s)
    ok = [False] * n + [True]  # ok[i] = s[i:] can be split (suffix version, so we can prune going forward)
    for i in range(n - 1, -1, -1):
        ok[i] = any(i + L <= n and ok[i + L] and s[i:i + L] in vocab for L in lengths)
    out = []

    def build(i, parts):
        if i == n:
            out.append(" ".join(parts))
            return
        for L in lengths:
            if i + L <= n and ok[i + L] and s[i:i + L] in vocab:
                build(i + L, parts + [s[i:i + L]])

    if ok[0]:
        build(0, [])
    return sorted(out)
