def max_non_overlapping(intervals: list[tuple[int, int]]) -> int:
    count, free_from = 0, float("-inf")
    for s, e in sorted(intervals, key=lambda iv: iv[1]):  # earliest finish first
        if s >= free_from:  # half-open: starting exactly when the last one ends is fine
            count += 1
            free_from = e
    return count


def min_arrows(balloons: list[tuple[int, int]]) -> int:
    arrows, last_shot = 0, float("-inf")
    for s, e in sorted(balloons, key=lambda b: b[1]):
        if s > last_shot:  # closed: a balloon touching the last arrow's x is already popped
            arrows += 1
            last_shot = e  # shoot as late as possible while still hitting this balloon
    return arrows
