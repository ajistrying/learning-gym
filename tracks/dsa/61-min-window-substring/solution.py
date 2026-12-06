from collections import Counter


def min_window(s: str, t: str) -> str:
    if not t:
        return ""
    need = Counter(t)
    have = Counter()
    formed, required = 0, len(need)
    best_len, best_start = len(s) + 1, 0
    left = 0
    for right, ch in enumerate(s):
        have[ch] += 1
        if have[ch] == need[ch]:
            formed += 1
        while formed == required:
            if right - left + 1 < best_len:
                best_len, best_start = right - left + 1, left
            out = s[left]
            have[out] -= 1
            if have[out] < need[out]:
                formed -= 1
            left += 1
    return s[best_start:best_start + best_len] if best_len <= len(s) else ""


def find_anagrams(s: str, p: str) -> list[int]:
    m = len(p)
    if m == 0 or m > len(s):
        return []
    need, window = Counter(p), Counter(s[:m])
    out = [0] if window == need else []
    for i in range(m, len(s)):
        window[s[i]] += 1
        window[s[i - m]] -= 1
        if window[s[i - m]] == 0:
            del window[s[i - m]]
        if window == need:
            out.append(i - m + 1)
    return out
