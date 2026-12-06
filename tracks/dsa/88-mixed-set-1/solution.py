from collections import deque


def almost_palindrome(s: str) -> bool:
    def is_pal(lo, hi):
        part = s[lo:hi + 1]
        return part == part[::-1]

    lo, hi = 0, len(s) - 1
    while lo < hi:
        if s[lo] != s[hi]:
            return is_pal(lo + 1, hi) or is_pal(lo, hi - 1)  # the one deletion must be one of these two
        lo += 1
        hi -= 1
    return True


def price_spans(prices) -> list[int]:
    spans, stack = [], []  # stack of (price, span) with strictly decreasing prices
    for p in prices:
        span = 1
        while stack and stack[-1][0] <= p:
            span += stack.pop()[1]
        stack.append((p, span))
        spans.append(span)
    return spans


def alphabet_order(words) -> str:
    letters = {c for w in words for c in w}
    after = {c: set() for c in letters}
    indegree = dict.fromkeys(letters, 0)
    for w1, w2 in zip(words, words[1:]):
        for a, b in zip(w1, w2):
            if a != b:
                if b not in after[a]:
                    after[a].add(b)
                    indegree[b] += 1
                break
        else:
            if len(w1) > len(w2):  # "abc" before "ab" can't happen in any alphabet
                return ""
    ready = deque(c for c in letters if indegree[c] == 0)
    order = []
    while ready:
        c = ready.popleft()
        order.append(c)
        for d in after[c]:
            indegree[d] -= 1
            if indegree[d] == 0:
                ready.append(d)
    return "".join(order) if len(order) == len(letters) else ""
