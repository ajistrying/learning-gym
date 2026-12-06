def _centers(n):
    # 2n - 1 centers: on each character (odd length) and between each pair (even length)
    for c in range(2 * n - 1):
        yield c // 2, c // 2 + c % 2


def longest_palindrome(s: str) -> str:
    best = (0, 0)  # half-open [lo, hi)
    for lo, hi in _centers(len(s)):
        while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
            lo, hi = lo - 1, hi + 1
        if hi - lo - 1 > best[1] - best[0]:
            best = (lo + 1, hi)
    return s[best[0]:best[1]]


def count_palindromes(s: str) -> int:
    total = 0
    for lo, hi in _centers(len(s)):
        while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
            total += 1
            lo, hi = lo - 1, hi + 1
    return total


def min_palindrome_cuts(s: str) -> int:
    n = len(s)
    pal = [[False] * n for _ in range(n)]  # pal[i][j] = s[i..j] (inclusive) is a palindrome
    cuts = [0] * n  # cuts[j] = fewest cuts so that every piece of s[:j+1] is a palindrome
    for j in range(n):
        best = j  # cut before every character
        for i in range(j + 1):
            if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):  # column j-1 is already filled
                pal[i][j] = True
                best = 0 if i == 0 else min(best, cuts[i - 1] + 1)
        cuts[j] = best
    return cuts[-1] if n else 0
