def prefix_function(s: str) -> list[int]:
    pi = [0] * len(s)
    for i in range(1, len(s)):
        k = pi[i - 1]
        while k and s[i] != s[k]:
            k = pi[k - 1]
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    return pi


def kmp_search(text: str, pattern: str) -> list[int]:
    pi, m = prefix_function(pattern), len(pattern)
    out, k = [], 0
    for i, c in enumerate(text):
        while k and c != pattern[k]:
            k = pi[k - 1]
        if c == pattern[k]:
            k += 1
        if k == m:
            out.append(i - m + 1)
            k = pi[k - 1]
    return out


def rabin_karp_search(text: str, pattern: str, base: int = 911_382_323, mod: int = (1 << 61) - 1) -> list[int]:
    n, m = len(text), len(pattern)
    if m > n:
        return []
    top = pow(base, m - 1, mod)  # weight of the char leaving the window
    hp = ht = 0
    for i in range(m):
        hp = (hp * base + ord(pattern[i])) % mod
        ht = (ht * base + ord(text[i])) % mod
    out = []
    for i in range(n - m + 1):
        if ht == hp and text[i:i + m] == pattern:  # equal hashes may still collide: verify
            out.append(i)
        if i + m < n:
            ht = ((ht - ord(text[i]) * top) * base + ord(text[i + m])) % mod
    return out


def longest_repeated_substring(s: str) -> str:
    mod, base = (1 << 61) - 1, 911_382_323

    def repeat_of_length(L):
        """Start of a substring of length L that occurs twice, else -1."""
        if L == 0:
            return 0
        top, h, seen = pow(base, L - 1, mod), 0, {}
        for i in range(L):
            h = (h * base + ord(s[i])) % mod
        for i in range(len(s) - L + 1):
            if i:
                h = ((h - ord(s[i - 1]) * top) * base + ord(s[i + L - 1])) % mod
            j = seen.setdefault(h, i)
            if j != i and s[j:j + L] == s[i:i + L]:
                return i
        return -1

    lo, hi = 0, len(s) - 1  # invariant: a repeat of length lo exists; none longer than hi
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if repeat_of_length(mid) >= 0:
            lo = mid
        else:
            hi = mid - 1
    start = repeat_of_length(lo) if lo else 0
    return s[start:start + lo]
