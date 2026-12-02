def first_true(lo: int, hi: int, pred) -> int:
    hi += 1  # hi + 1 stands for "none in range"; never passed to pred
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def isqrt(n: int) -> int:
    return first_true(0, n, lambda x: x * x > n) - 1
